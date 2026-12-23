import type { ApiClient } from '../api/types';
import { createButton } from '../dom/create-button';
import { createElement } from '../dom/create-element';
import { describeError } from '../format/describe-error';
import { isSupportedFile } from './is-supported-file';
import { runEachLimited } from './run-each-limited';

/** Creates the drop zone, the file button and the per-file progress list. */
export function createUploadPanel(client: ApiClient, onUploaded: () => void): HTMLElement {
  const input = createElement('input', {
    className: 'visually-hidden',
    attributes: { type: 'file', multiple: '', accept: '.pdf,.png,.jpg,.jpeg,.xml,.zip', tabindex: '-1', 'aria-hidden': 'true' },
  });
  const list = createElement('ul', { className: 'upload-list', attributes: { 'aria-label': 'Archivos enviados' } });
  const announcer = createElement('p', { className: 'visually-hidden', attributes: { role: 'status' } });
  const clear = createButton('Limpiar lista', () => {
    list.querySelectorAll('li[data-done]').forEach((item) => item.remove());
    clear.hidden = true;
  }, 'ghost');
  clear.hidden = true;

  const upload = async (files: File[]): Promise<void> => {
    let failures = 0;
    const entries = files.map((file) => {
      const state = createElement('span', { className: 'upload-state', text: 'En espera' });
      const bar = createElement('progress', { attributes: { 'aria-label': `Envío de ${file.name}`, max: '100', value: '0' } });
      const row = createElement('li', {}, [createElement('span', { className: 'upload-name', text: file.name }), bar, state]);
      list.prepend(row);
      return { file, row, state, bar };
    });
    await runEachLimited(entries, 2, async ({ file, row, state, bar }) => {
      const finish = (text: string, tone: string): void => {
        state.textContent = text;
        row.dataset.tone = tone;
        row.dataset.done = '';
        bar.remove();
        clear.hidden = false;
      };
      try {
        if (!isSupportedFile(file.name)) {
          failures++;
          finish('✕ No se envió: solo se admiten PDF, PNG, JPG, XML y ZIP.', 'danger');
          return;
        }
        const result = await client.uploadDocument(file, (fraction) => {
          const percent = Math.round(fraction * 100);
          bar.setAttribute('value', String(percent));
          state.textContent = `Enviando ${percent} %`;
        });
        if (result.is_duplicate) finish('= Ya estaba cargado; no se repitió.', 'warning');
        else finish('✓ Recibido', 'success');
        onUploaded();
      } catch (error) {
        failures++;
        finish(`✕ No se envió: ${describeError(error)}`, 'danger');
      }
    });
    announcer.textContent = `Envío terminado: ${files.length - failures} de ${files.length} archivos recibidos.`;
  };

  const zone = createElement('section', { className: 'drop-zone', attributes: { 'aria-label': 'Cargar documentos' } }, [
    createElement('p', {}, [
      createElement('strong', { text: 'Arrastre aquí sus facturas' }),
      createElement('span', { text: ' PDF, PNG, JPG, XML o ZIP de la DIAN; puede soltar varias a la vez.' }),
    ]),
    createButton('Elegir archivos', () => input.click(), 'primary'),
    input,
  ]);
  input.addEventListener('change', () => {
    void upload([...(input.files ?? [])]);
    input.value = '';
  });
  zone.addEventListener('dragover', (event) => {
    event.preventDefault();
    zone.classList.add('is-over');
  });
  zone.addEventListener('dragleave', (event) => {
    if (!zone.contains(event.relatedTarget as Node | null)) zone.classList.remove('is-over');
  });
  zone.addEventListener('drop', (event) => {
    event.preventDefault();
    zone.classList.remove('is-over');
    void upload([...(event.dataTransfer?.files ?? [])]);
  });

  return createElement('div', { className: 'upload' }, [zone, list, clear, announcer]);
}
