import { createElement } from '../dom/create-element';
import type { DocumentChange } from './field-types';

/** A before and after table of changed fields; `marked` paths were also changed by someone else. */
export function renderChangeTable(
  changes: DocumentChange[],
  headings: [string, string] = ['Antes', 'Después'],
  marked: ReadonlySet<string> = new Set(),
): HTMLElement {
  if (!changes.length) return createElement('p', { className: 'rv-muted', text: 'Sin cambios en los datos.' });
  const rows = changes.map((change) =>
    createElement('tr', { className: marked.has(change.path) ? 'rv-clash' : '' }, [
      createElement('th', {
        text: marked.has(change.path) ? `${change.label} (cambiado por ambos)` : change.label,
        attributes: { scope: 'row' },
      }),
      createElement('td', { text: change.before }),
      createElement('td', { text: change.after }),
    ]),
  );
  return createElement('table', { className: 'rv-changes' }, [
    createElement('thead', {}, [createElement('tr', {}, ['Campo', ...headings].map((text) => createElement('th', { text })))]),
    createElement('tbody', {}, rows),
  ]);
}
