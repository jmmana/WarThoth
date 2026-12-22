import type { Line } from '../api/types';
import { createButton } from '../dom/create-button';
import { createElement } from '../dom/create-element';
import { createBoundField } from './create-bound-field';
import { removeListItem } from './remove-list-item';
import { renderTaxRows } from './render-tax-rows';
import type { FormContext } from './review-types';

const keys = [
  'description', 'product_code', 'printed_line_number', 'quantity', 'unit', 'unit_price',
  'discount', 'taxable_base', 'line_total',
] as const;

/** One editable line of the detail with its own taxes. */
export function renderLineCard(context: FormContext, line: Line, index: number): HTMLElement {
  const path = `/lines/${index}`;
  return createElement('fieldset', { className: 'rv-line', attributes: { 'data-path': path } }, [
    createElement('legend', { text: `Línea ${index + 1}` }),
    createElement('div', { className: 'rv-remove' }, [
      createButton('Quitar línea', () => {
        removeListItem(context.draft.document, context.draft.document.lines, '/lines', index);
        context.onStructureChange('/lines');
      }, 'ghost', `Quitar línea ${index + 1}`),
    ]),
    createElement('div', { className: 'rv-grid' }, keys.map((key) => createBoundField(context, line, key, `${path}/${key}`))),
    renderTaxRows(context, line.taxes, `${path}/taxes`),
  ]);
}
