import '@warlockcode/warui/components/button/war-button';
import { createElement } from './create-element';

/** Creates a small WarUI button; `name` is the accessible name when the label alone is ambiguous. */
export function createButton(
  label: string,
  onClick: () => void,
  variant: 'primary' | 'outlined' | 'ghost' = 'outlined',
  name?: string,
): HTMLElement {
  return createElement('war-button', {
    text: label,
    attributes: { variant, size: 'sm', ...(name ? { 'aria-label': name } : {}) },
    onClick,
  });
}
