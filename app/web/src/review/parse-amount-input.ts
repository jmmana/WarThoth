import type { ParsedInput } from './field-types';

const invalid = (raw: string): ParsedInput => ({
  value: raw,
  error: 'No es un número válido. Escríbalo como 1.234.567,89.',
});

/** Turns Colombian (or unambiguous English) typing into a contract decimal string, using string operations only. */
export function parseAmountInput(raw: string): ParsedInput {
  const compact = raw.replace(/\s|\$|COP/gi, '');
  if (compact === '') return raw.trim() === '' ? { value: null } : invalid(raw);
  const match = /^(-?)([0-9.,]+)$/.exec(compact);
  if (!match) return invalid(raw);
  const sign = match[1] ?? '';
  const body = match[2] ?? '';
  const dots = body.split('.').length - 1;
  const commas = body.split(',').length - 1;

  let decimalMark = '';
  let groupMark = '';
  let isDoubtful = false;
  if (dots && commas) {
    decimalMark = body.lastIndexOf(',') > body.lastIndexOf('.') ? ',' : '.';
    groupMark = decimalMark === ',' ? '.' : ',';
    isDoubtful = decimalMark === '.';
  } else if (commas === 1) {
    decimalMark = ',';
    isDoubtful = /^[1-9][0-9]{0,2},[0-9]{3}$/.test(body);
  } else if (commas > 1) {
    groupMark = ',';
    isDoubtful = true;
  } else if (dots === 1) {
    if (/^[1-9][0-9]{0,2}\.[0-9]{3}$/.test(body)) {
      groupMark = '.';
      isDoubtful = true;
    } else {
      decimalMark = '.';
      isDoubtful = true;
    }
  } else if (dots > 1) {
    groupMark = '.';
  }

  const parts = decimalMark ? body.split(decimalMark) : [body];
  if (parts.length > 2) return invalid(raw);
  const [integerText = '', fraction] = parts;
  if (fraction !== undefined && !/^[0-9]+$/.test(fraction)) return invalid(raw);
  const groups = groupMark ? integerText.split(groupMark) : [integerText];
  const isGrouped =
    groups.length === 1
      ? /^[0-9]+$/.test(groups[0] ?? '')
      : /^[0-9]{1,3}$/.test(groups[0] ?? '') && groups.slice(1).every((group) => /^[0-9]{3}$/.test(group));
  if (!isGrouped) return invalid(raw);

  const integer = groups.join('').replace(/^0+(?=[0-9])/, '');
  const unsigned = fraction === undefined ? integer : `${integer}.${fraction}`;
  const value = /^[0.]+$/.test(unsigned) ? unsigned : `${sign}${unsigned}`;
  if (!isDoubtful) return { value };
  const understood =
    fraction === undefined ? `${value} sin decimales` : `${value.replace('.', ',')} (la coma marca los decimales)`;
  return { value, note: `Escribió «${raw.trim()}»: se entendió ${understood}.` };
}
