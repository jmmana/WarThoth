/** Plain Spanish names of the contract fields, and how each one is typed. */
import type { FieldKind } from './field-types';

export const fieldLabels: Readonly<Record<string, string>> = {
  family: 'Tipo de documento',
  number: 'Número',
  issue_date: 'Fecha de emisión',
  due_date: 'Fecha de vencimiento',
  currency: 'Moneda',
  purchase_order_reference: 'Orden de compra',
  name: 'Nombre',
  tax_id: 'NIT o identificación',
  printed_line_number: 'N.º impreso',
  product_code: 'Código',
  description: 'Descripción',
  quantity: 'Cantidad',
  unit: 'Unidad',
  unit_price: 'Precio unitario',
  discount: 'Descuento',
  taxable_base: 'Base',
  line_total: 'Total de la línea',
  code: 'Impuesto',
  rate: 'Tarifa %',
  amount: 'Valor',
  is_withholding: 'Es retención',
  subtotal: 'Subtotal',
  discount_total: 'Descuentos',
  charge_total: 'Cargos',
  tax_total: 'Total de impuestos',
  withholding_total: 'Total de retenciones',
  grand_total: 'Total',
};

export const fieldKinds: Readonly<Record<string, FieldKind>> = {
  issue_date: 'date',
  due_date: 'date',
  currency: 'currency',
  quantity: 'amount',
  unit_price: 'amount',
  discount: 'amount',
  taxable_base: 'amount',
  line_total: 'amount',
  rate: 'amount',
  amount: 'amount',
  subtotal: 'amount',
  discount_total: 'amount',
  charge_total: 'amount',
  tax_total: 'amount',
  withholding_total: 'amount',
  grand_total: 'amount',
};

export const taxNames: Readonly<Record<string, string>> = {
  IVA: 'IVA',
  INC: 'Impuesto al consumo (INC)',
  ICA: 'ICA',
  RET_IVA: 'Retención de IVA',
  RET_FUENTE: 'Retención en la fuente',
  RET_ICA: 'Retención de ICA',
  OTHER: 'Otro impuesto',
};

export const familyNames: Readonly<Record<string, string>> = {
  invoice: 'Factura',
  credit_note: 'Nota crédito',
  debit_note: 'Nota débito',
};
