import '@warlockcode/warui/components/checkbox/war-checkbox';
import type { Tax } from '../api/types';
import { createButton } from '../dom/create-button';
import { createElement } from '../dom/create-element';
import { createBoundField } from './create-bound-field';
import { createChoiceField } from './create-choice-field';
import { createEmptyTax } from './create-empty-tax';
import { describeFieldPath } from './describe-field-path';
import { taxNames } from './field-labels';
import { removeListItem } from './remove-list-item';
import type { FormContext } from './review-types';

type Checkbox = HTMLElement & { label: string; checked: boolean };

/** The editable taxes of a line or of the whole document, with the buttons to add and remove them. */
export function renderTaxRows(context: FormContext, taxes: Tax[], listPath: string): HTMLElement {
  const rows = taxes.map((tax, index) => {
    const path = `${listPath}/${index}`;
    const withholding = createElement('war-checkbox', {
      className: 'rv-withholding',
      attributes: { 'data-path': `${path}/is_withholding`, size: 'sm' },
    }) as Checkbox;
    withholding.label = 'Es retención';
    withholding.checked = tax.is_withholding;
    withholding.addEventListener('war-change', () => {
      tax.is_withholding = Boolean(withholding.checked);
      context.onChange();
    });
    return createElement('div', { className: 'rv-tax', attributes: { 'data-path': path } }, [
      createChoiceField(context, tax, 'code', `${path}/code`, taxNames),
      createBoundField(context, tax, 'rate', `${path}/rate`),
      createBoundField(context, tax, 'taxable_base', `${path}/taxable_base`),
      createBoundField(context, tax, 'amount', `${path}/amount`),
      withholding,
      createButton('Quitar', () => {
        removeListItem(context.draft.document, taxes, listPath, index);
        context.onStructureChange(`${listPath}/add`);
      }, 'ghost', `Quitar ${describeFieldPath(path)}`),
    ]);
  });
  const add = createButton('Agregar impuesto', () => {
    taxes.push(createEmptyTax());
    context.onStructureChange(`${listPath}/${taxes.length - 1}/code`);
  }, 'ghost');
  add.dataset['path'] = `${listPath}/add`;
  return createElement('div', { className: 'rv-taxes', attributes: { 'data-path': listPath } }, [...rows, add]);
}
