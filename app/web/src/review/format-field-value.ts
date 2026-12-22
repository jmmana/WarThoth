import { familyNames, fieldKinds, taxNames } from './field-labels';
import { formatAmount } from '../format/format-amount';
import { formatDate } from '../format/format-date';

/** Text a person reads for the value of one contract field. */
export function formatFieldValue(key: string, value: unknown): string {
  if (value === null || value === undefined || value === '') return '(vacío)';
  if (typeof value === 'boolean') return value ? 'Sí' : 'No';
  const text = String(value);
  if (key === 'code') return taxNames[text] ?? text;
  if (key === 'family') return familyNames[text] ?? text;
  if (fieldKinds[key] === 'amount') return formatAmount(text);
  if (fieldKinds[key] === 'date') return formatDate(text);
  return text;
}
