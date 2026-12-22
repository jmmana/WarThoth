import { createElement } from '../dom/create-element';
import type { DocumentChange } from './field-types';
import { openDialog } from './open-dialog';
import { renderChangeTable } from './render-change-table';

/** Shows what will be saved, and how ambiguous typing was understood, and asks for the reason. */
export function askRevisionReason(
  parent: HTMLElement,
  changes: DocumentChange[],
  notes: { label: string; note?: string }[],
  isApproved: boolean,
): Promise<{ action: string | null; text: string }> {
  const understood = notes.length
    ? [
        createElement('h3', { text: 'Confirme cómo se entendió' }),
        createElement('ul', {}, notes.map((issue) => createElement('li', { text: `${issue.label}. ${issue.note}` }))),
      ]
    : [];
  const warning = isApproved
    ? [createElement('p', { className: 'rv-error', text: 'Al guardar se anula la aprobación anterior.' })]
    : [];
  return openDialog(parent, {
    title: 'Guardar una versión nueva',
    body: [renderChangeTable(changes), ...understood, ...warning],
    input: { label: 'Motivo de la corrección', isRequired: true },
    actions: [{ id: 'save', label: 'Guardar', isPrimary: true }],
  });
}
