import { createButton } from '../dom/create-button';
import { createElement } from '../dom/create-element';
import { createBoundField } from './create-bound-field';
import { createChoiceField } from './create-choice-field';
import { createEmptyLine } from './create-empty-line';
import { familyNames } from './field-labels';
import { renderCufeField } from './render-cufe-field';
import { renderLineCard } from './render-line-card';
import { renderTaxRows } from './render-tax-rows';
import type { FormContext } from './review-types';

/** The whole editable reading: header, parties, totals, lines and document taxes. */
export function renderInvoiceForm(context: FormContext, cufe?: string | null): HTMLElement {
  const { document } = context.draft;
  const section = (title: string, className: string, children: Node[]): HTMLElement =>
    createElement('section', { className: `rv-section ${className}` }, [createElement('h3', { text: title }), ...children]);
  const grid = (target: object, path: string, keys: string[]): HTMLElement =>
    createElement('div', { className: 'rv-grid' }, keys.map((key) => createBoundField(context, target, key, `${path}/${key}`)));

  const header = grid(document.header, '/header', ['number', 'issue_date', 'due_date', 'currency', 'purchase_order_reference']);
  header.prepend(createChoiceField(context, document, 'family', '/family', familyNames));

  const addLine = createButton('Agregar línea', () => {
    document.lines.push(createEmptyLine());
    context.onStructureChange(`/lines/${document.lines.length - 1}/description`);
  });
  addLine.dataset['path'] = '/lines';

  return createElement('div', { className: 'rv-form' }, [
    section('Encabezado', 'rv-header', cufe ? [header, renderCufeField(cufe)] : [header]),
    createElement('div', { className: 'rv-parties' }, [
      section('Emisor', 'rv-party', [grid(document.issuer, '/issuer', ['name', 'tax_id'])]),
      section('Receptor', 'rv-party', [grid(document.receiver, '/receiver', ['name', 'tax_id'])]),
    ]),
    section('Totales', 'rv-totals', [
      grid(document.totals, '/totals', ['subtotal', 'discount_total', 'charge_total', 'tax_total', 'withholding_total', 'grand_total']),
    ]),
    section(`Líneas (${document.lines.length})`, 'rv-lines', [
      ...document.lines.map((line, index) => renderLineCard(context, line, index)),
      addLine,
    ]),
    section('Impuestos y retenciones del documento', 'rv-header-taxes', [
      renderTaxRows(context, document.header_taxes, '/header_taxes'),
    ]),
  ]);
}
