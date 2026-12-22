import { createElement } from '../dom/create-element';
import type { DocumentChange } from './field-types';
import { openDialog } from './open-dialog';
import { renderChangeTable } from './render-change-table';

/** Compares the server's changes with the person's and asks how to continue: `merge`, `discard` or nothing. */
export async function askConflictChoice(
  parent: HTMLElement,
  server: DocumentChange[],
  mine: DocumentChange[],
): Promise<string | null> {
  const clashes = new Set(server.map((change) => change.path).filter((path) => mine.some((own) => own.path === path)));
  const { action } = await openDialog(parent, {
    title: 'Alguien guardó otra versión mientras usted editaba',
    body: [
      createElement('p', { text: 'No se ha perdido nada. Compare y elija cómo seguir.' }),
      createElement('h3', { text: 'Cambios en el servidor' }),
      renderChangeTable(server, ['Antes', 'En el servidor'], clashes),
      createElement('h3', { text: 'Sus cambios sin guardar' }),
      renderChangeTable(mine, ['Antes', 'Suyo'], clashes),
    ],
    actions: [
      { id: 'discard', label: 'Descartar los míos' },
      { id: 'merge', label: 'Unir y revisar (si chocan, queda el mío)', isPrimary: true },
    ],
  });
  return action;
}
