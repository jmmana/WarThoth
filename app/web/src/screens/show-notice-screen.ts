import { createElement } from '../dom/create-element';
import { createLogo } from './create-logo';

/** Replaces the whole app with a short message, such as an expired session. */
export function showNoticeScreen(root: HTMLElement, title: string, text: string, action?: HTMLElement): void {
  const heading = createElement('h1', { text: title, attributes: { tabindex: '-1' } });
  root.replaceChildren(
    createElement('main', { className: 'notice' }, [
      createLogo(),
      heading,
      createElement('p', { text }),
      ...(action ? [action] : []),
    ]),
  );
  heading.focus();
}
