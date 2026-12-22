import { fieldLabels } from './field-labels';

const sections: Readonly<Record<string, string>> = {
  header: 'Encabezado',
  issuer: 'Emisor',
  receiver: 'Receptor',
  totals: 'Totales',
  header_taxes: 'Impuestos del documento',
  lines: 'Líneas',
};

/** Names a JSON Pointer in words, such as "Línea 2 · impuesto 1 · Valor". */
export function describeFieldPath(path: string): string {
  const [first = '', ...rest] = path.split('/').slice(1);
  if (first === 'lines' && rest.length) {
    const [line, key, tax, taxKey] = rest;
    const parts = [`Línea ${Number(line) + 1}`];
    if (key === 'taxes') {
      if (tax !== undefined) parts.push(`impuesto ${Number(tax) + 1}`);
      if (taxKey !== undefined) parts.push(fieldLabels[taxKey] ?? 'campo');
    } else if (key !== undefined) parts.push(fieldLabels[key] ?? 'campo');
    return parts.join(' · ');
  }
  if (first === 'header_taxes' && rest.length) {
    const [tax, key] = rest;
    const name = `Impuesto del documento ${Number(tax) + 1}`;
    return key === undefined ? name : `${name} · ${fieldLabels[key] ?? 'campo'}`;
  }
  const key = rest[0];
  if (key === undefined) return sections[first] ?? fieldLabels[first] ?? 'El documento';
  const label = fieldLabels[key] ?? 'campo';
  return first === 'issuer' || first === 'receiver' ? `${sections[first]} · ${label}` : label;
}
