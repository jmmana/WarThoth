import { describe, expect, it } from 'vitest';
import { formatAmount } from '../src/format/format-amount';
import { formatDate } from '../src/format/format-date';

describe('formatAmount', () => {
  it('groups thousands and keeps the printed decimals', () => {
    expect(formatAmount('171500.00')).toBe('171.500,00');
    expect(formatAmount('-1234567.5', 'COP')).toBe('COP -1.234.567,5');
    expect(formatAmount('0')).toBe('0');
  });
  it('keeps every digit beyond float precision', () => {
    expect(formatAmount('12345678901234567890.10')).toBe('12.345.678.901.234.567.890,10');
  });
  it('shows a dash for missing values and leaves unknown text alone', () => {
    expect(formatAmount(null, 'COP')).toBe('—');
    expect(formatAmount('1e5')).toBe('1e5');
  });
});

describe('formatDate', () => {
  it('reorders without time zones', () => {
    expect(formatDate('2026-12-22')).toBe('22/12/2026');
    expect(formatDate(null)).toBe('—');
  });
});
