import type { ParsedInput } from './field-types';

const months = [
  'enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio',
  'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre',
];

/** Reads DD/MM/AAAA or AAAA-MM-DD typing and returns a real calendar date in ISO form. */
export function parseDateInput(raw: string): ParsedInput {
  const text = raw.trim();
  if (text === '') return { value: null };
  const local = /^([0-9]{1,2})[/.-]([0-9]{1,2})[/.-]([0-9]{4})$/.exec(text);
  const iso = /^([0-9]{4})-([0-9]{1,2})-([0-9]{1,2})$/.exec(text);
  const [year, month, day] = local
    ? [Number(local[3]), Number(local[2]), Number(local[1])]
    : iso
      ? [Number(iso[1]), Number(iso[2]), Number(iso[3])]
      : [0, 0, 0];
  const isLeap = (year % 4 === 0 && year % 100 !== 0) || year % 400 === 0;
  const lengths = [31, isLeap ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  if (year < 1000 || day < 1 || day > (lengths[month - 1] ?? 0)) {
    return { value: raw, error: 'Esa fecha no existe. Escríbala como DD/MM/AAAA.' };
  }
  const pad = (part: number): string => String(part).padStart(2, '0');
  return { value: `${year}-${pad(month)}-${pad(day)}`, note: `${day} de ${months[month - 1]} de ${year}` };
}
