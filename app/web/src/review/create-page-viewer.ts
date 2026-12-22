import type { ApiClient } from '../api/types';
import { createButton } from '../dom/create-button';
import { createElement } from '../dom/create-element';

/** The original pages with page change, zoom, fit to width and drag to move. */
export function createPageViewer(client: ApiClient, documentId: string, pageCount: number): HTMLElement {
  let page = 1;
  let zoom = 100;
  const image = createElement('img', { attributes: { draggable: 'false' } });
  const counter = createElement('span', { className: 'rv-counter', attributes: { 'aria-live': 'polite' } });
  const scale = createElement('span', { className: 'rv-counter' });
  const problem = createElement('p', { className: 'rv-error', text: 'No se pudo cargar la imagen de esta página.' });
  const stage = createElement('div', {
    className: 'rv-stage',
    attributes: { tabindex: '0', 'aria-label': 'Imagen del documento. Use las flechas para moverse.' },
  }, [problem, image]);

  const previous = createButton('‹', () => show(page - 1), 'outlined', 'Página anterior');
  const next = createButton('›', () => show(page + 1), 'outlined', 'Página siguiente');

  function show(wanted: number): void {
    page = Math.min(Math.max(wanted, 1), pageCount);
    problem.hidden = true;
    image.hidden = false;
    image.alt = `Página ${page} del documento`;
    image.src = client.getPageImageUrl(documentId, page);
    counter.textContent = `Página ${page} de ${pageCount}`;
    previous.toggleAttribute('disabled', page === 1);
    next.toggleAttribute('disabled', page === pageCount);
    stage.scrollTo(0, 0);
  }

  function resize(wanted: number): void {
    zoom = Math.min(Math.max(wanted, 50), 400);
    image.style.width = `${zoom}%`;
    scale.textContent = `${zoom} %`;
  }

  image.addEventListener('error', () => {
    image.hidden = true;
    problem.hidden = false;
  });
  stage.addEventListener('wheel', (event) => {
    if (!event.ctrlKey) return;
    event.preventDefault();
    resize(zoom + (event.deltaY < 0 ? 10 : -10));
  }, { passive: false });
  stage.addEventListener('pointerdown', (event) => {
    if (event.button !== 0 || event.pointerType === 'touch') return;
    const from = { x: event.clientX + stage.scrollLeft, y: event.clientY + stage.scrollTop };
    const move = (moved: PointerEvent): void => stage.scrollTo(from.x - moved.clientX, from.y - moved.clientY);
    stage.setPointerCapture(event.pointerId);
    stage.addEventListener('pointermove', move);
    stage.addEventListener('lostpointercapture', () => stage.removeEventListener('pointermove', move), { once: true });
  });

  show(1);
  resize(100);
  return createElement('section', { className: 'rv-viewer', attributes: { 'aria-label': 'Documento original' } }, [
    createElement('div', { className: 'rv-viewer-bar' }, [
      previous, counter, next,
      createElement('span', { className: 'rv-spacer' }),
      createButton('−', () => resize(zoom - 25), 'outlined', 'Alejar'),
      scale,
      createButton('+', () => resize(zoom + 25), 'outlined', 'Acercar'),
      createButton('Ajustar', () => resize(100), 'outlined', 'Ajustar al ancho'),
    ]),
    stage,
  ]);
}
