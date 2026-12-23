import type { DocumentPage, Status } from '../api/types';
import { createElement } from '../dom/create-element';
import { statusPresentations } from '../format/status-presentations';

/** Creates the status filter buttons with their counts. */
export function createStatusFilters(onSelect: (status: Status | undefined) => void): {
  element: HTMLElement;
  update(counts: DocumentPage['counts'], selected: Status | undefined): void;
} {
  const statuses = [undefined, ...(Object.keys(statusPresentations) as Status[])];
  const entries = statuses.map((status) => {
    const count = createElement('span', { className: 'count', text: '0' });
    const button = createElement('button', {
      className: 'filter',
      attributes: { type: 'button', ...(status ? { title: statusPresentations[status].help } : {}) },
      onClick: () => onSelect(status),
    }, [createElement('span', { text: status ? statusPresentations[status].label : 'Todas' }), count]);
    return { status, button, count };
  });
  return {
    element: createElement(
      'div',
      { className: 'filters', attributes: { role: 'group', 'aria-label': 'Filtrar por estado' } },
      entries.map((entry) => entry.button),
    ),
    update(counts, selected) {
      const total = Object.values(counts).reduce((sum, value) => sum + value, 0);
      for (const { status, button, count } of entries) {
        count.textContent = String(status ? (counts[status] ?? 0) : total);
        button.setAttribute('aria-pressed', String(status === selected));
      }
    },
  };
}
