import { createElement } from '../dom/create-element';

/** The CUFE of the XML, shown in full and never editable. */
export function renderCufeField(cufe: string): HTMLElement {
  const box = createElement('textarea', { attributes: { readonly: '', rows: '2', spellcheck: 'false' } });
  box.value = cufe;
  return createElement('label', { className: 'rv-cufe' }, [createElement('span', { text: 'CUFE' }), box]);
}
