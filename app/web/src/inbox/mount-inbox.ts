import type { ApiClient, DocumentPage, DocumentSummary, Status } from '../api/types';
import { createBanner } from '../dom/create-banner';
import { createButton } from '../dom/create-button';
import { createElement } from '../dom/create-element';
import { downloadBlob } from '../dom/download-blob';
import { describeError } from '../format/describe-error';
import { statusPresentations } from '../format/status-presentations';
import { confirmRemoval } from './confirm-removal';
import { createDocumentRow, type RowActions } from './create-document-row';
import { createStatusFilters } from './create-status-filters';
import { createUploadPanel } from './create-upload-panel';
import { hasPendingDocuments } from './has-pending-documents';

export type Inbox = {
  element: HTMLElement;
  refresh(): Promise<void>;
  /** The document before or after the given one in the current list. */
  findNeighbor(documentId: string, direction: -1 | 1): Promise<string | null>;
  setIsActive(isActive: boolean): void;
  dispose(): void;
};

const PAGE_SIZE = 50;
const REFRESH_DELAY = 2500;

/** Builds the inbox: upload, filters, search, table, export and live refresh. */
export function mountInbox(client: ApiClient, openDocument: (documentId: string) => void): Inbox {
  let page: DocumentPage = { items: [], next_cursor: null, counts: {} };
  let status: Status | undefined;
  let search = '';
  let pageCount = 1;
  let requestNumber = 0;
  let renderedSignature = '';
  let isActive = true;
  let isDisposed = false;
  let timer: ReturnType<typeof setTimeout> | undefined;
  let searchTimer: ReturnType<typeof setTimeout> | undefined;

  const problem = createBanner('danger');
  const showProblem = (message: string): void => {
    problem.textContent = message;
    problem.hidden = message === '';
  };

  const rows = createElement('tbody');
  const headings = ['Archivo', 'Emisor', 'Número', 'Fecha', 'Total', 'Estado', 'Acciones'].map((text) =>
    createElement('th', { text, className: text === 'Total' ? 'amount' : '', attributes: { scope: 'col' } }),
  );
  const table = createElement('table', { attributes: { 'aria-label': 'Documentos' } }, [
    createElement('thead', {}, [createElement('tr', {}, headings)]),
    rows,
  ]);
  const placeholder = createElement('div', { className: 'placeholder', attributes: { role: 'status' } }, [
    createElement('p', { text: 'Cargando documentos…' }),
  ]);

  const exportButton = createButton('Exportar aprobadas (CSV)', () => {
    void client.exportCsv().then(
      (blob) => downloadBlob(blob, 'warthoth-aprobadas.csv'),
      (error) => showProblem(describeError(error)),
    );
  });
  const more = createButton('Cargar más', () => {
    pageCount++;
    void refresh();
  });
  more.hidden = true;

  const actions: RowActions = {
    open: (summary) => openDocument(summary.id),
    retry: (summary) => void act(() => client.retryDocument(summary.id)),
    remove: (summary) =>
      void confirmRemoval(summary.file_name).then((isConfirmed) => {
        if (isConfirmed) return act(() => client.deleteDocument(summary.id));
        return undefined;
      }),
  };

  const filters = createStatusFilters((selected) => {
    status = selected;
    pageCount = 1;
    filters.update(page.counts, status);
    void refresh();
  });

  const searchInput = createElement('input', {
    className: 'search',
    attributes: { type: 'search', placeholder: 'Buscar por archivo, emisor o número', 'aria-label': 'Buscar documentos' },
  });
  searchInput.addEventListener('input', () => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => {
      search = searchInput.value.trim();
      pageCount = 1;
      void refresh();
    }, 300);
  });

  async function act(action: () => Promise<void>): Promise<void> {
    try {
      await action();
      await refresh();
    } catch (error) {
      showProblem(describeError(error));
    }
  }

  function render(): void {
    filters.update(page.counts, status);
    more.hidden = page.next_cursor === null;
    exportButton.toggleAttribute('disabled', !page.counts.approved);
    // Unchanged rows are left alone so that focus and reading position survive the refresh.
    const signature = JSON.stringify([page.items, status, search]);
    if (signature === renderedSignature) return;
    renderedSignature = signature;
    const focusedKey = (document.activeElement as HTMLElement | null)?.dataset.key;
    rows.replaceChildren(...page.items.map((item) => createDocumentRow(item, actions)));
    if (focusedKey) rows.querySelector<HTMLElement>(`[data-key="${CSS.escape(focusedKey)}"]`)?.focus();
    table.hidden = page.items.length === 0;
    placeholder.hidden = page.items.length > 0;
    if (page.items.length === 0) {
      const isFiltered = status !== undefined || search !== '';
      placeholder.replaceChildren(
        createElement('h2', { text: isFiltered ? 'Sin resultados' : 'Todavía no hay documentos' }),
        createElement('p', {
          text: isFiltered
            ? `No hay documentos ${status ? `en «${statusPresentations[status].label}» ` : ''}que coincidan.`
            : 'Cargue la primera factura con el recuadro de arriba.',
        }),
      );
    }
  }

  async function refresh(): Promise<void> {
    clearTimeout(timer);
    if (isDisposed) return;
    const current = ++requestNumber;
    try {
      const items: DocumentSummary[] = [];
      let cursor: string | undefined;
      let latest: DocumentPage | undefined;
      for (let index = 0; index < pageCount; index++) {
        latest = await client.listDocuments({
          ...(status ? { status } : {}), search, limit: PAGE_SIZE, ...(cursor ? { cursor } : {}),
        });
        items.push(...latest.items);
        cursor = latest.next_cursor ?? undefined;
        if (!cursor) break;
      }
      if (current !== requestNumber || !latest) return;
      page = { items, next_cursor: latest.next_cursor, counts: latest.counts };
      showProblem('');
      render();
    } catch (error) {
      if (current !== requestNumber) return;
      showProblem(describeError(error));
      if (renderedSignature === '') {
        placeholder.replaceChildren(
          createElement('p', { text: 'No se pudo cargar la bandeja.' }),
          createButton('Reintentar', () => void refresh()),
        );
      }
    }
    clearTimeout(timer);
    if (isActive && !isDisposed && hasPendingDocuments(page)) timer = setTimeout(() => void refresh(), REFRESH_DELAY);
  }

  const element = createElement('main', { className: 'inbox', attributes: { id: 'main', tabindex: '-1' } }, [
    createElement('h1', { text: 'Bandeja' }),
    createUploadPanel(client, () => void refresh()),
    createElement('div', { className: 'toolbar' }, [filters.element, searchInput, exportButton]),
    createElement('p', {
      className: 'hint',
      text: '«Verificada» significa que pasó las comprobaciones automáticas; ninguna persona la ha aprobado todavía.',
    }),
    problem,
    createElement('div', { className: 'table-scroll' }, [table]),
    placeholder,
    more,
  ]);
  table.hidden = true;
  filters.update(page.counts, status);
  exportButton.setAttribute('disabled', '');
  void refresh();

  return {
    element,
    refresh,
    async findNeighbor(documentId, direction) {
      let index = page.items.findIndex((item) => item.id === documentId);
      if (index < 0) return null;
      if (direction === 1 && index === page.items.length - 1 && page.next_cursor) {
        pageCount++;
        await refresh();
        index = page.items.findIndex((item) => item.id === documentId);
      }
      return page.items[index + direction]?.id ?? null;
    },
    setIsActive(value) {
      isActive = value;
      element.hidden = !value;
      if (value) void refresh();
      else clearTimeout(timer);
    },
    dispose() {
      isDisposed = true;
      clearTimeout(timer);
      clearTimeout(searchTimer);
    },
  };
}
