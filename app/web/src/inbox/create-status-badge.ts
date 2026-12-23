import type { Status } from '../api/types';
import { createElement } from '../dom/create-element';
import { statusPresentations } from '../format/status-presentations';

/** Creates the status label: symbol and word, so colour is never the only cue. */
export function createStatusBadge(status: Status): HTMLElement {
  const { label, symbol, tone, help } = statusPresentations[status] ?? {
    label: status, symbol: '?', tone: 'neutral', help: '',
  };
  return createElement('span', { className: 'badge', attributes: { 'data-tone': tone, title: help } }, [
    createElement('span', { text: symbol, attributes: { 'aria-hidden': 'true' } }),
    createElement('span', { text: label }),
  ]);
}
