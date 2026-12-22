import '@warlockcode/warui/components/text-box/war-text-box';
import { formatAmount } from '../format/format-amount';
import { formatDate } from '../format/format-date';
import { createElement } from '../dom/create-element';
import { fieldKinds, fieldLabels } from './field-labels';
import type { ParsedInput } from './field-types';
import { parseAmountInput } from './parse-amount-input';
import { parseDateInput } from './parse-date-input';
import type { FormContext } from './review-types';

type TextBox = HTMLElement & {
  value: string; label: string; helperText: string; errorText: string; invalid: boolean | undefined;
};

/** A labelled text box that writes what was typed into one value of the draft, as the contract wants it. */
export function createBoundField(context: FormContext, target: object, key: string, path: string): HTMLElement {
  const record = target as Record<string, string | null>;
  const kind = fieldKinds[key] ?? 'text';
  const { draft } = context;
  const input = createElement('war-text-box', {
    className: `rv-field rv-field-${kind} rv-key-${key}`,
    attributes: { 'data-path': path, size: 'sm' },
  }) as TextBox;

  const show = (): string => {
    const value = record[key] ?? null;
    if (value === null) return '';
    return kind === 'amount' ? formatAmount(value) : kind === 'date' ? formatDate(value) : value;
  };

  const parse = (raw: string): ParsedInput => {
    if (kind === 'amount') return parseAmountInput(raw);
    if (kind === 'date') return parseDateInput(raw);
    const text = raw.trim();
    if (text === '') return { value: null };
    if (kind !== 'currency') return { value: raw };
    const code = text.toUpperCase();
    return /^[A-Z]{3}$/.test(code) ? { value: code } : { value: raw, error: 'La moneda son tres letras, como COP.' };
  };

  const explain = (isFinished: boolean): void => {
    const issue = draft.issues.get(target)?.get(key);
    const isWrong = Boolean(issue?.error) && isFinished;
    input.invalid = isWrong ? true : undefined;
    input.errorText = isWrong ? (issue?.error ?? '') : '';
    input.helperText = isWrong ? '' : (issue?.note ?? '');
  };

  input.label = fieldLabels[key] ?? key;
  input.value = show();
  explain(true);

  input.addEventListener('war-input', (event) => {
    const typed = (event as CustomEvent<{ value: string }>).detail.value;
    // The box is controlled (it was given a value), so what was typed has to be handed back.
    input.value = typed;
    const parsed = parse(typed);
    const issues = draft.issues.get(target) ?? new Map();
    draft.issues.set(target, issues);
    if (parsed.error) {
      issues.set(key, { raw: typed, error: parsed.error });
    } else {
      record[key] = parsed.value;
      if (parsed.note) issues.set(key, { raw: typed, note: parsed.note });
      else issues.delete(key);
      if (parsed.value !== null) delete draft.document.field_states[path];
    }
    explain(false);
    context.onChange();
  });
  input.addEventListener('focusout', () => explain(true));
  return input;
}
