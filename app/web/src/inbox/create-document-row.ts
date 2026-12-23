import type { DocumentSummary } from '../api/types';
import { createButton } from '../dom/create-button';
import { createElement } from '../dom/create-element';
import { formatAmount } from '../format/format-amount';
import { formatDate } from '../format/format-date';
import { createStatusBadge } from './create-status-badge';

export type RowActions = {
  open(document: DocumentSummary): void;
  retry(document: DocumentSummary): void;
  remove(document: DocumentSummary): void;
};

/** Creates one table row of the inbox. */
export function createDocumentRow(summary: DocumentSummary, actions: RowActions): HTMLTableRowElement {
  const cell = (text: string, className = ''): HTMLTableCellElement =>
    createElement('td', { text, className, attributes: { title: text } });
  const keyed = (element: HTMLElement, action: string): HTMLElement => {
    element.dataset.key = `${action}:${summary.id}`;
    return element;
  };
  const open = keyed(
    createElement('button', {
      className: 'link',
      text: summary.file_name,
      attributes: { type: 'button', title: `Abrir ${summary.file_name}` },
      onClick: () => actions.open(summary),
    }),
    'open',
  );
  const status = createElement('td', {}, [createStatusBadge(summary.status)]);
  if (summary.status === 'needs_review' && summary.reason_count > 0) {
    status.append(createElement('small', {
      text: summary.reason_count === 1 ? '1 motivo' : `${summary.reason_count} motivos`,
    }));
  }
  const buttons = createElement('td', { className: 'row-actions' });
  if (summary.status === 'failed') {
    buttons.append(keyed(
      createButton('Reintentar', () => actions.retry(summary), 'outlined', `Reintentar ${summary.file_name}`),
      'retry',
    ));
  }
  buttons.append(keyed(
    createButton('Borrar', () => actions.remove(summary), 'ghost', `Borrar ${summary.file_name}`),
    'remove',
  ));
  return createElement('tr', {}, [
    createElement('td', { className: 'file' }, [open]),
    cell(summary.issuer_name ?? '—', 'issuer'),
    cell(summary.number ?? '—'),
    cell(formatDate(summary.issue_date)),
    cell(formatAmount(summary.grand_total, summary.currency), 'amount'),
    status,
    buttons,
  ]);
}
