import { ApiError } from '../api/api-error';
import type { ApiClient, DocumentDetail, InvoiceExtraction } from '../api/types';
import { createButton } from '../dom/create-button';
import { createElement } from '../dom/create-element';
import { downloadBlob } from '../dom/download-blob';
import { describeError } from '../format/describe-error';
import { createStatusBadge } from '../inbox/create-status-badge';
import { askConflictChoice } from './ask-conflict-choice';
import { askDecision } from './ask-decision';
import { askRevisionReason } from './ask-revision-reason';
import { createPageViewer } from './create-page-viewer';
import { createReviewLayout, type Tab } from './create-review-layout';
import { describeReason } from './describe-reason';
import { listApprovalBlockers } from './list-approval-blockers';
import { listDocumentChanges } from './list-document-changes';
import { listInputIssues } from './list-input-issues';
import { mergeDocumentChanges } from './merge-document-changes';
import { openDialog } from './open-dialog';
import { readShortcut } from './read-shortcut';
import { renderChangeTable } from './render-change-table';
import { renderHistory } from './render-history';
import { renderInvoiceForm } from './render-invoice-form';
import { renderJsonPanel } from './render-json-panel';
import { renderReasonList } from './render-reason-list';
import type { Draft, FormContext } from './review-types';
import './review.css';

/** Edits that outlive an unmount the screen could not stop (browser back, session end). Memory only. */
const keptDrafts = new Map<string, Draft>();

/** Shows the review screen of one document inside `host`; returns its cleanup. */
export function mountReview(
  host: HTMLElement,
  options: { documentId: string; client: ApiClient; onClose(): void; onNavigate(direction: -1 | 1): void },
): () => void {
  const { documentId, client } = options;
  const listeners = new AbortController();
  let isDisposed = false;
  let isBusy = false;
  let poll: ReturnType<typeof setTimeout> | undefined;
  let detail: DocumentDetail | null = null;
  let draft: Draft | null = null;
  let tab: Tab = 'data';

  const layout = createReviewLayout({
    onClose: () => void leave(options.onClose),
    onPrevious: () => void leave(() => options.onNavigate(-1)),
    onNext: () => void leave(() => options.onNavigate(1)),
    onSave: () => void save(),
    onApprove: () => void decide('approved'),
    onReturn: () => void decide('returned'),
    onTab: (wanted) => showTab(wanted),
  });
  const { root, title, badge, verdict, message, unsaved, saveButton, approveButton, returnButton, blocked, tabButtons, content, panes } = layout;
  host.replaceChildren(root);
  const fitHeight = (): void => root.style.setProperty('--rv-top', `${Math.round(root.getBoundingClientRect().top + window.scrollY)}px`);
  fitHeight();

  function say(text: string, severity: 'info' | 'success' | 'warning' | 'error' = 'info'): void {
    message.textContent = text;
    message.setAttribute('severity', severity);
    message.hidden = text === '';
  }

  const listChanges = () => (draft ? listDocumentChanges(draft.base, draft.document) : []);
  const isDirty = (): boolean =>
    draft !== null && (listChanges().length > 0 || listInputIssues(draft).some((issue) => issue.error));

  function createDraft(revision: number, document: InvoiceExtraction): Draft {
    return { revision, base: document, document: structuredClone(document), issues: new WeakMap() };
  }

  function updateActions(): void {
    const dirty = isDirty();
    unsaved.textContent = dirty ? '● Cambios sin guardar' : '';
    saveButton.toggleAttribute('disabled', !dirty || isBusy);
    const blockers = detail ? listApprovalBlockers(detail, dirty) : ['Cargando…'];
    approveButton.toggleAttribute('disabled', blockers.length > 0 || isBusy);
    blocked.textContent = blockers.length && detail?.revisions.length ? `No se puede aprobar: ${blockers.join(' ')}` : '';
    returnButton.toggleAttribute(
      'disabled',
      isBusy || dirty || !detail?.revisions.length || detail.status === 'returned' || detail.status === 'processing',
    );
  }

  function focusPath(path: string): void {
    showTab('data');
    let wanted = path;
    let found: HTMLElement | null = null;
    // A reason may point at a list or a value without its own control: go up until something matches.
    while (!found && wanted) {
      found = content.querySelector<HTMLElement>(`[data-path="${CSS.escape(wanted)}"]`);
      wanted = wanted.slice(0, wanted.lastIndexOf('/'));
    }
    if (!found) return;
    const target = found.matches('fieldset, div') ? found.querySelector<HTMLElement>('[data-path]') ?? found : found;
    target.scrollIntoView({ block: 'center' });
    target.focus();
  }

  function downloadApproved(fileName: string): void {
    void client.exportDocument(documentId).then(
      (blob) => downloadBlob(blob, `${fileName.replace(/\.[^.]*$/, '')}.json`),
      (error) => say(describeError(error), 'error'),
    );
  }

  function showTab(wanted: Tab): void {
    const isSame = tab === wanted && content.hasChildNodes();
    tab = wanted;
    for (const [id, button] of tabButtons) button.setAttribute('aria-current', String(id === tab));
    if (!isSame) renderContent();
  }

  function renderContent(): void {
    content.replaceChildren();
    if (!detail) return;
    const latest = detail.revisions.at(-1);
    if (tab === 'history') content.append(renderHistory(detail));
    else if (tab === 'json') {
      const { file_name: fileName } = detail;
      content.append(renderJsonPanel(detail, isDirty(), () => downloadApproved(fileName)));
    }
    else if (!latest || !draft) {
      const isWaiting = detail.status === 'queued' || detail.status === 'processing';
      content.append(createElement('p', {
        text: detail.failure
          ? 'No se pudo leer este documento.'
          : isWaiting ? 'El documento se está leyendo. La pantalla se actualiza sola.' : 'Este documento no tiene una lectura.',
      }));
      if (detail.status === 'failed') {
        content.append(createButton('Reintentar lectura', () => {
          void client.retryDocument(documentId).then(load, (error) => say(describeError(error), 'error'));
        }, 'primary'));
      }
    } else {
      const context: FormContext = {
        draft,
        onChange: updateActions,
        onStructureChange: (path) => {
          const top = content.scrollTop;
          renderContent();
          content.scrollTop = top;
          updateActions();
          focusPath(path);
        },
      };
      content.append(
        renderReasonList(latest.reasons, focusPath),
        renderInvoiceForm(context),
        createElement('p', { className: 'rv-muted', text: 'Teclas cuando no está escribiendo: K anterior, J siguiente, S guardar, A aprobar.' }),
      );
    }
  }

  /** Redraws everything that depends on the server's answer; unsaved edits in `draft` are kept. */
  function show(next: DocumentDetail): void {
    detail = next;
    const latest = next.revisions.at(-1);
    title.textContent = next.file_name;
    title.title = next.file_name;
    badge.replaceChildren(createStatusBadge(next.status));
    verdict.dataset['status'] = next.status;
    verdict.textContent =
      next.status === 'accepted' ? '⚙ Verificada solo por la máquina: ninguna persona la ha aprobado.'
      : next.status === 'approved' ? `★ Aprobada por una persona (versión ${next.decisions.at(-1)?.revision ?? next.revision}).`
      : next.status === 'returned' ? `↩ Devuelta por una persona${next.decisions.at(-1)?.reason ? `: ${next.decisions.at(-1)?.reason}` : '.'}`
      : '';
    if (!latest) draft = null;
    else if (!draft) {
      const kept = keptDrafts.get(documentId);
      keptDrafts.delete(documentId);
      if (!kept) draft = createDraft(latest.number, latest.document);
      else if (kept.revision === latest.number) draft = kept;
      else {
        draft = createDraft(latest.number, latest.document);
        draft.document = mergeDocumentChanges(kept.base, kept.document, latest.document);
      }
      if (kept) say('Se recuperaron sus cambios sin guardar. Revíselos y guárdelos.', 'warning');
    }
    panes.querySelector('.rv-viewer, .rv-no-image')?.remove();
    const hasImage = next.source !== 'xml' && next.page_count > 0;
    panes.classList.toggle('rv-single', !hasImage);
    panes.prepend(
      hasImage
        ? createPageViewer(client, documentId, next.page_count)
        : createElement('p', {
            className: 'rv-no-image',
            text: next.source === 'xml'
              ? 'Este documento es un XML: no hay imagen de página. Los datos vienen del archivo.'
              : 'Todavía no hay imagen de este documento.',
          }),
    );
    content.replaceChildren();
    showTab(tab);
    updateActions();
  }

  async function load(): Promise<void> {
    clearTimeout(poll);
    try {
      const next = await client.getDocument(documentId);
      if (isDisposed) return;
      show(next);
      if (next.status === 'queued' || next.status === 'processing') poll = setTimeout(() => void load(), 2000);
    } catch (error) {
      if (isDisposed) return;
      title.textContent = 'No se pudo abrir el documento';
      say(describeError(error), 'error');
      content.replaceChildren(createButton('Volver a intentar', () => { say(''); void load(); }, 'primary'));
    }
  }

  /** Takes a new server answer as the clean starting point. */
  function adopt(next: DocumentDetail): void {
    draft = null;
    keptDrafts.delete(documentId);
    show(next);
  }

  async function resolveConflict(): Promise<void> {
    const theirs = await client.getDocument(documentId);
    const latest = theirs.revisions.at(-1);
    if (isDisposed || !draft || !latest) return;
    const server = listDocumentChanges(draft.base, latest.document);
    const mine = listChanges();
    const action = await askConflictChoice(root, server, mine);
    if (isDisposed || !draft || action === null) return;
    if (action === 'discard') {
      adopt(theirs);
      say('Se descartaron sus cambios y se muestra la versión del servidor.');
      return;
    }
    const merged = createDraft(latest.number, latest.document);
    merged.document = mergeDocumentChanges(draft.base, draft.document, latest.document);
    draft = merged;
    show(theirs);
    say('Sus cambios se pusieron sobre la versión nueva. Revíselos y guarde.', 'warning');
  }

  /** Returns true when the revision was saved. */
  async function save(): Promise<boolean> {
    if (!draft || isBusy) return false;
    const issues = listInputIssues(draft);
    const wrong = issues.find((issue) => issue.error);
    if (wrong) {
      say(`${wrong.label}: ${wrong.error}`, 'error');
      focusPath(wrong.path);
      return false;
    }
    const changes = listChanges();
    if (!changes.length) return false;
    const notes = issues.filter((issue) => issue.note && changes.some((change) => change.path === issue.path));
    isBusy = true;
    updateActions();
    try {
      const { action, text } = await askRevisionReason(root, changes, notes, detail?.status === 'approved');
      if (action !== 'save' || isDisposed) return false;
      const next = await client.createRevision(documentId, {
        expected_revision: draft.revision,
        document: draft.document,
        reason: text,
      });
      if (isDisposed) return true;
      adopt(next);
      say(`Versión ${next.revision} guardada y comprobada de nuevo.`, 'success');
      return true;
    } catch (error) {
      if (isDisposed) return false;
      if (error instanceof ApiError && error.code === 'revision_conflict') {
        await resolveConflict().catch((failure) => say(describeError(failure), 'error'));
      } else say(`${describeError(error)} Sus cambios siguen en pantalla.`, 'error');
      return false;
    } finally {
      isBusy = false;
      if (!isDisposed) updateActions();
    }
  }

  async function decide(decision: 'approved' | 'returned'): Promise<void> {
    const latest = detail?.revisions.at(-1);
    if (!detail || !latest || isBusy || isDirty()) return;
    if (decision === 'approved' && listApprovalBlockers(detail, false).length) return;
    const isApproval = decision === 'approved';
    const warnings = isApproval ? latest.reasons.map((reason) => describeReason(reason).text) : [];
    isBusy = true;
    updateActions();
    try {
      const { action, text } = await askDecision(root, decision, latest.number, warnings);
      if (action !== decision || isDisposed) return;
      const next = await client.createDecision(documentId, {
        expected_revision: latest.number,
        decision,
        ...(text ? { reason: text } : {}),
      });
      if (isDisposed) return;
      adopt(next);
      say(isApproval ? 'Documento aprobado.' : 'Documento devuelto.', 'success');
    } catch (error) {
      if (isDisposed) return;
      if (error instanceof ApiError && error.code === 'revision_conflict') {
        adopt(await client.getDocument(documentId));
        say('El documento cambió en el servidor. Revise la versión nueva antes de decidir.', 'warning');
      } else if (error instanceof ApiError && error.code === 'has_blocking_reasons') {
        say('No se puede aprobar: hay errores de formato o faltan datos obligatorios.', 'error');
      } else say(describeError(error), 'error');
    } finally {
      isBusy = false;
      if (!isDisposed) updateActions();
    }
  }

  async function leave(go: () => void): Promise<void> {
    if (isBusy) return;
    if (isDirty()) {
      const { action } = await openDialog(root, {
        title: 'Hay cambios sin guardar',
        body: [renderChangeTable(listChanges())],
        actions: [
          { id: 'discard', label: 'Descartar cambios' },
          { id: 'save', label: 'Guardar primero', isPrimary: true },
        ],
      });
      if (action === null || isDisposed) return;
      if (action === 'save' && !(await save())) return;
      if (action === 'discard') draft = null;
    }
    go();
  }

  document.addEventListener('keydown', (event) => {
    const shortcut = readShortcut(event);
    if (!shortcut || root.querySelector('dialog')) return;
    event.preventDefault();
    if (shortcut === 'previous') void leave(() => options.onNavigate(-1));
    else if (shortcut === 'next') void leave(() => options.onNavigate(1));
    else if (shortcut === 'save') void save();
    else void decide('approved');
  }, { signal: listeners.signal });
  window.addEventListener('beforeunload', (event) => {
    if (isDirty()) event.preventDefault();
  }, { signal: listeners.signal });
  window.addEventListener('resize', fitHeight, { signal: listeners.signal });

  showTab('data');
  updateActions();
  void load();

  return () => {
    if (draft && isDirty()) keptDrafts.set(documentId, draft);
    isDisposed = true;
    clearTimeout(poll);
    listeners.abort();
    root.querySelector('dialog')?.close();
    root.remove();
  };
}
