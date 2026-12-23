import { describe, expect, it } from 'vitest';
import type { DocumentDetail, InvoiceExtraction } from '../../src/api/types';
import { describeReason } from '../../src/review/describe-reason';
import { formatAmount } from '../../src/format/format-amount';
import { listApprovalBlockers } from '../../src/review/list-approval-blockers';
import { listDocumentChanges } from '../../src/review/list-document-changes';
import { mergeDocumentChanges } from '../../src/review/merge-document-changes';
import { parseAmountInput } from '../../src/review/parse-amount-input';
import { parseDateInput } from '../../src/review/parse-date-input';
import { removeListItem } from '../../src/review/remove-list-item';
import example from '../../../../schemas/invoice-extraction/examples/f1-two-rates.json';

const reading = (): InvoiceExtraction => structuredClone(example) as InvoiceExtraction;

describe('amounts', () => {
  it.each([
    ['1.234.567,89', '1234567.89'],
    ['$ 171.500,00', '171500.00'],
    ['171500', '171500'],
    ['-1.234,5', '-1234.5'],
    ['0,4', '0.4'],
    ['0.400', '0.400'],
    ['1,234.56', '1234.56'],
    ['1.250', '1250'],
    ['1,250', '1.250'],
    ['1250.5', '1250.5'],
    ['007', '7'],
    ['-0', '0'],
    ['12345678901234567890,123456', '12345678901234567890.123456'],
  ])('reads %s', (typed, value) => {
    expect(parseAmountInput(typed)).toMatchObject({ value });
    expect(parseAmountInput(typed).error).toBeUndefined();
  });
  it('turns an empty field into null, never zero', () => {
    expect(parseAmountInput('  ')).toEqual({ value: null });
  });
  it.each(['abc', '1.23.4', '12,', '1,2,3', '.5', '$', '1.2345,6'])('rejects %s', (typed) => {
    expect(parseAmountInput(typed).error).toBeDefined();
  });
  it('says how an ambiguous value was understood', () => {
    expect(parseAmountInput('1.250').note).toContain('1250 sin decimales');
    expect(parseAmountInput('1,250').note).toContain('1,250');
    expect(parseAmountInput('1.234,50').note).toBeUndefined();
  });
  it('shows Colombian separators', () => {
    expect(formatAmount('1234567.89')).toBe('1.234.567,89');
    expect(formatAmount('-1000')).toBe('-1.000');
    expect(formatAmount('0.50')).toBe('0,50');
  });
});

describe('dates', () => {
  it('accepts local and ISO typing', () => {
    expect(parseDateInput('22/12/2026').value).toBe('2026-12-22');
    expect(parseDateInput('2026-1-5').value).toBe('2026-01-05');
    expect(parseDateInput('29/02/2028').error).toBeUndefined();
    expect(parseDateInput('')).toEqual({ value: null });
  });
  it.each(['29/02/2026', '31/04/2026', '12/22/2026', '1/1/26', 'ayer'])('rejects %s', (typed) => {
    expect(parseDateInput(typed).error).toBeDefined();
  });
});

describe('changes', () => {
  it('lists edited fields in words', () => {
    const after = reading();
    after.lines[1]!.taxes[0]!.rate = '19';
    after.totals.grand_total = null;
    expect(listDocumentChanges(reading(), after).map((change) => [change.label, change.before, change.after])).toEqual([
      ['Línea 2 · impuesto 1 · Tarifa %', '5', '19'],
      ['Total', '171.500', '(vacío)'],
    ]);
  });
  it('reports one removed line as one change', () => {
    const after = reading();
    after.lines.splice(0, 1);
    const changes = listDocumentChanges(reading(), after);
    expect(changes).toHaveLength(1);
    expect(changes[0]).toMatchObject({ kind: 'removed', label: 'Línea 1' });
  });
  it('keeps both sides when the server changed other fields', () => {
    const mine = reading();
    const theirs = reading();
    mine.header.number = 'F-1';
    mine.totals.subtotal = '1';
    theirs.totals.subtotal = '2';
    theirs.issuer.name = 'Otro';
    const merged = mergeDocumentChanges(reading(), mine, theirs);
    expect([merged.header.number, merged.totals.subtotal, merged.issuer.name]).toEqual(['F-1', '1', 'Otro']);
  });
  it('moves field states with their rows', () => {
    const document = reading();
    document.field_states = { '/lines/0/unit': 'absent', '/lines/1/unit': 'unreadable' };
    removeListItem(document, document.lines, '/lines', 0);
    expect(document.field_states).toEqual({ '/lines/0/unit': 'unreadable' });
  });
});

describe('reasons', () => {
  it('writes an arithmetic mismatch in plain words', () => {
    expect(
      describeReason({ code: 'arithmetic_mismatch', path: '/totals/grand_total', expected: '171500', observed: '170000' }),
    ).toEqual({ text: 'La suma no cuadra en Total: calculado 171.500, leído 170.000.', path: '/totals/grand_total' });
  });
  it('takes the field from a contract error and hides the validator text', () => {
    const described = describeReason({ code: 'contract_error', detail: "/lines/0/quantity: 'x' does not match" });
    expect(described.path).toBe('/lines/0/quantity');
    expect(described.text).not.toContain('match');
  });
  it('gives a safe generic text to unknown codes', () => {
    expect(describeReason({ code: '<img>', detail: 'secret' }).text).not.toMatch(/img|secret/);
  });
  it('blocks approval for missing essentials and unsaved changes, not for sums', () => {
    const detail = {
      status: 'needs_review',
      revisions: [{ reasons: [{ code: 'arithmetic_mismatch', path: '/totals/subtotal' }] }],
    } as unknown as DocumentDetail;
    expect(listApprovalBlockers(detail, false)).toEqual([]);
    expect(listApprovalBlockers(detail, true)).toHaveLength(1);
    detail.revisions[0]!.reasons = [{ code: 'missing_essential', path: '/header/number' }];
    expect(listApprovalBlockers(detail, false)[0]).toContain('Número');
  });
});
