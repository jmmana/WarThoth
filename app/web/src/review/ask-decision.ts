import type { DecisionKind } from '../api/types';
import { createElement } from '../dom/create-element';
import { openDialog } from './open-dialog';

/** Confirms an approval or a return; a reason is required to return or to approve with warnings. */
export function askDecision(
  parent: HTMLElement,
  decision: DecisionKind,
  revision: number,
  warnings: string[],
): Promise<{ action: string | null; text: string }> {
  const isApproval = decision === 'approved';
  const isRequired = !isApproval || warnings.length > 0;
  return openDialog(parent, {
    title: `${isApproval ? 'Aprobar' : 'Devolver'} la versión ${revision}`,
    body: warnings.length
      ? [
          createElement('p', { text: 'Todavía hay avisos. Para aprobar así, explique por qué:' }),
          createElement('ul', {}, warnings.map((warning) => createElement('li', { text: warning }))),
        ]
      : [createElement('p', { text: isApproval ? 'Confirma que los datos coinciden con el documento.' : 'El documento quedará marcado como devuelto.' })],
    input: { label: isRequired ? 'Motivo' : 'Comentario (opcional)', isRequired },
    actions: [{ id: decision, label: isApproval ? 'Aprobar' : 'Devolver', isPrimary: true }],
  });
}
