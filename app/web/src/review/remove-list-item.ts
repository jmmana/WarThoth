import type { InvoiceExtraction } from '../api/types';

/** Removes one line or tax and keeps the `field_states` pointers on the rows they described. */
export function removeListItem(document: InvoiceExtraction, list: unknown[], listPath: string, index: number): void {
  list.splice(index, 1);
  const states: InvoiceExtraction['field_states'] = {};
  for (const [pointer, state] of Object.entries(document.field_states)) {
    const match = pointer.startsWith(`${listPath}/`) ? /^([0-9]+)(\/.*)?$/.exec(pointer.slice(listPath.length + 1)) : null;
    const at = match ? Number(match[1]) : -1;
    if (at === index) continue;
    states[at > index ? `${listPath}/${at - 1}${match?.[2] ?? ''}` : pointer] = state;
  }
  document.field_states = states;
}
