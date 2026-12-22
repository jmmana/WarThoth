import { createElement } from './create-element';

/** Creates a hidden error or warning message, announced when it appears. */
export function createBanner(tone: 'danger' | 'warning'): HTMLElement {
  const banner = createElement('p', {
    className: 'banner',
    attributes: { role: tone === 'danger' ? 'alert' : 'status', 'data-tone': tone },
  });
  banner.hidden = true;
  return banner;
}
