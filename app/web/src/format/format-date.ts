/** Formats `YYYY-MM-DD` as `DD/MM/YYYY` without time zone conversions. */
export function formatDate(date: string | null): string {
  if (date === null) return '—';
  const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(date);
  return match ? `${match[3]}/${match[2]}/${match[1]}` : date;
}
