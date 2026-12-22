const decimalPattern = /^(-?)(\d+)(?:\.(\d+))?$/;

/** Formats a contract decimal string as `171.500,00`, digit by digit and never as a number. */
export function formatAmount(amount: string | null, currency: string | null = null): string {
  if (amount === null) return '—';
  const match = decimalPattern.exec(amount);
  if (!match) return amount;
  const [, sign = '', whole = '', fraction] = match;
  const grouped = whole.replace(/\B(?=(\d{3})+(?!\d))/g, '.');
  const text = `${sign}${grouped}${fraction === undefined ? '' : `,${fraction}`}`;
  return currency ? `${currency} ${text}` : text;
}
