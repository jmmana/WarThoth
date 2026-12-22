import type { DocumentDetail } from '../api/types';
import { describeReason } from './describe-reason';

/** Why the latest revision cannot be approved now; an empty list means it can. */
export function listApprovalBlockers(detail: DocumentDetail, hasUnsavedChanges: boolean): string[] {
  const latest = detail.revisions.at(-1);
  if (!latest) return ['Todavía no hay una lectura que aprobar.'];
  if (detail.status === 'queued' || detail.status === 'processing') return ['El documento todavía se está procesando.'];
  if (hasUnsavedChanges) return ['Hay cambios sin guardar. Guárdelos para aprobar lo que está viendo.'];
  if (detail.status === 'approved') return ['Esta versión ya está aprobada.'];
  return latest.reasons
    .filter((reason) => reason.code === 'contract_error' || reason.code === 'missing_essential')
    .map((reason) => describeReason(reason).text);
}
