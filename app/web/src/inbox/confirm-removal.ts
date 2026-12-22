import '@warlockcode/warui/components/alert-dialog/war-alert-dialog';
import type { WarAlertDialog } from '@warlockcode/warui/components/alert-dialog/war-alert-dialog';
import { createElement } from '../dom/create-element';

/** Asks before deleting and says that the person's own file stays where it is. */
export async function confirmRemoval(fileName: string): Promise<boolean> {
  const dialog = createElement('war-alert-dialog') as WarAlertDialog;
  Object.assign(dialog, {
    intent: 'danger',
    hideIcon: true,
    heading: '¿Borrar este documento?',
    description:
      `Se borran de WarThoth la copia de «${fileName}», su lectura y sus correcciones. ` +
      'Su archivo original no se borra: sigue donde usted lo tiene.',
    confirmLabel: 'Borrar',
    cancelLabel: 'Cancelar',
  });
  document.body.append(dialog);
  try {
    return (await dialog.show()).confirmed;
  } finally {
    setTimeout(() => dialog.remove(), 500);
  }
}
