import { createElement } from '../dom/create-element';

/** Creates the WarThoth logo in the variant of the current colour scheme. */
export function createLogo(): HTMLElement {
  return createElement('picture', { className: 'logo' }, [
    createElement('source', { attributes: { srcset: '/logo-dark.svg', media: '(prefers-color-scheme: dark)' } }),
    createElement('img', { attributes: { src: '/logo-light.svg', alt: 'WarThoth', width: '167', height: '40' } }),
  ]);
}
