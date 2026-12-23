import '@warlockcode/warui/components/alert/war-alert';
import { createButton } from '../dom/create-button';
import { createElement } from '../dom/create-element';

export type Tab = 'data' | 'history' | 'json';

export type LayoutHandlers = {
  onClose(): void;
  onPrevious(): void;
  onNext(): void;
  onSave(): void;
  onApprove(): void;
  onReturn(): void;
  onTab(tab: Tab): void;
};

/** The fixed parts of the screen: top bar, message, panes, action bar and tabs. */
export function createReviewLayout(handlers: LayoutHandlers) {
  const title = createElement('h1', { className: 'rv-title', text: 'Cargando…' });
  const badge = createElement('span');
  const verdict = createElement('p', { className: 'rv-verdict', attributes: { role: 'status' } });
  const message = createElement('war-alert', { className: 'rv-message', attributes: { 'show-icon': '' } });
  const unsaved = createElement('span', { className: 'rv-unsaved', attributes: { 'aria-live': 'polite' } });
  const saveButton = createButton('Guardar (S)', handlers.onSave, 'primary');
  const approveButton = createButton('Aprobar (A)', handlers.onApprove);
  const returnButton = createButton('Devolver', handlers.onReturn);
  const blocked = createElement('p', { className: 'rv-blocked' });
  const tabButtons = new Map<Tab, HTMLButtonElement>(
    ([['data', 'Datos'], ['history', 'Historial'], ['json', 'JSON']] as const).map(([id, label]) => [
      id,
      createElement('button', { className: 'rv-tab', text: label, attributes: { type: 'button' }, onClick: () => handlers.onTab(id) }),
    ]),
  );
  const content = createElement('div', { className: 'rv-content' });
  const side = createElement('section', { className: 'rv-side', attributes: { 'aria-label': 'Datos leídos' } }, [
    createElement('div', { className: 'rv-actions' }, [
      createElement('nav', { className: 'rv-tabs', attributes: { 'aria-label': 'Vistas' } }, [...tabButtons.values()]),
      createElement('span', { className: 'rv-spacer' }),
      unsaved, saveButton, returnButton, approveButton,
    ]),
    blocked,
    content,
  ]);
  const panes = createElement('div', { className: 'rv-panes' }, [side]);
  const root = createElement('main', { className: 'rv' }, [
    createElement('div', { className: 'rv-top' }, [
      createButton('← Bandeja', handlers.onClose),
      createButton('‹ Anterior (K)', handlers.onPrevious, 'ghost', 'Documento anterior'),
      createButton('Siguiente (J) ›', handlers.onNext, 'ghost', 'Documento siguiente'),
      title, badge, verdict,
    ]),
    message,
    panes,
  ]);
  message.hidden = true;
  return { root, title, badge, verdict, message, unsaved, saveButton, approveButton, returnButton, blocked, tabButtons, content, panes };
}
