import type { DocumentDetail } from '../api/types';
import { createElement } from '../dom/create-element';
import { listDocumentChanges } from './list-document-changes';
import { renderChangeTable } from './render-change-table';

/** Revisions with what each one changed, and the decisions people took; newest first. */
export function renderHistory(detail: DocumentDetail): HTMLElement {
  const when = (iso: string): string => {
    const date = new Date(iso);
    return Number.isNaN(date.getTime()) ? iso : date.toLocaleString('es-CO', { dateStyle: 'medium', timeStyle: 'short' });
  };
  const decisions = [...detail.decisions].reverse().map((decision) =>
    createElement('li', {
      text: `${decision.decision === 'approved' ? '★ Aprobada' : '↩ Devuelta'} la versión ${decision.revision} · ${when(decision.created_at)}${
        decision.reason ? ` · Motivo: ${decision.reason}` : ''
      }`,
    }),
  );
  const revisions = detail.revisions.map((revision, index) => {
    const previous = detail.revisions[index - 1];
    return createElement('article', { className: 'rv-revision' }, [
      createElement('h4', {
        text: `Versión ${revision.number} · ${revision.author === 'engine' ? 'Lectura automática' : 'Corrección de una persona'} · ${when(revision.created_at)}`,
      }),
      ...(revision.reason ? [createElement('p', { text: `Motivo: ${revision.reason}` })] : []),
      previous
        ? renderChangeTable(listDocumentChanges(previous.document, revision.document))
        : createElement('p', { className: 'rv-muted', text: 'Primera lectura. No se modifica nunca.' }),
    ]);
  });
  return createElement('div', { className: 'rv-history' }, [
    createElement('h3', { text: 'Decisiones' }),
    decisions.length ? createElement('ul', {}, decisions) : createElement('p', { className: 'rv-muted', text: 'Todavía no hay decisiones.' }),
    createElement('h3', { text: 'Versiones' }),
    ...revisions.reverse(),
  ]);
}
