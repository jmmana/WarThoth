import '@warlockcode/warui/components/text-area/war-text-area';
import { createButton } from '../dom/create-button';
import { createElement } from '../dom/create-element';

export type DialogRequest = {
  title: string;
  body?: Node[];
  input?: { label: string; isRequired: boolean };
  actions: { id: string; label: string; isPrimary?: boolean }[];
};

/** Asks a question in a modal dialog; `action` is null when it is dismissed with Escape or cancelled. */
export function openDialog(parent: HTMLElement, request: DialogRequest): Promise<{ action: string | null; text: string }> {
  return new Promise((resolve) => {
    const dialog = createElement('dialog', { className: 'rv-dialog', attributes: { 'aria-label': request.title } });
    const field = request.input
      ? (createElement('war-text-area', { attributes: { rows: '3' } }) as HTMLElement & { label: string; value: string })
      : null;
    if (field && request.input) field.label = request.input.label;
    const error = createElement('p', { className: 'rv-error', attributes: { role: 'alert' } });
    let answer: { action: string | null; text: string } = { action: null, text: '' };

    const choose = (action: string | null, isPrimary: boolean): void => {
      const text = (field?.value ?? '').trim();
      if (isPrimary && request.input?.isRequired && !text) {
        error.textContent = 'Escriba el motivo para continuar.';
        field?.focus();
        return;
      }
      answer = { action, text };
      dialog.close();
    };

    dialog.append(
      createElement('h2', { text: request.title }),
      createElement('div', { className: 'rv-dialog-body' }, request.body ?? []),
      ...(field ? [field, error] : []),
      createElement('div', { className: 'rv-dialog-actions' }, [
        createButton('Cancelar', () => choose(null, false), 'ghost'),
        ...request.actions.map((action) =>
          createButton(action.label, () => choose(action.id, action.isPrimary ?? false), action.isPrimary ? 'primary' : 'outlined'),
        ),
      ]),
    );
    dialog.addEventListener('close', () => {
      dialog.remove();
      resolve(answer);
    });
    parent.append(dialog);
    dialog.showModal();
  });
}
