import '@warlockcode/warui/components/select/war-select';
import { createElement } from '../dom/create-element';
import { fieldLabels } from './field-labels';
import type { FormContext } from './review-types';

type Select = HTMLElement & { label: string; value: unknown; options: { value: string; label: string }[] };

/** A labelled list for a value with a fixed set of choices. */
export function createChoiceField(
  context: FormContext,
  target: object,
  key: string,
  path: string,
  names: Readonly<Record<string, string>>,
): HTMLElement {
  const record = target as Record<string, string | null>;
  const select = createElement('war-select', {
    className: `rv-field rv-key-${key}`,
    attributes: { 'data-path': path, size: 'sm' },
  }) as Select;
  select.label = fieldLabels[key] ?? key;
  select.options = Object.entries(names).map(([value, label]) => ({ value, label }));
  select.value = record[key] ?? '';
  select.addEventListener('war-change', () => {
    const chosen = typeof select.value === 'string' && select.value !== '' ? select.value : null;
    if (chosen === record[key]) return;
    record[key] = chosen;
    context.onChange();
  });
  return select;
}
