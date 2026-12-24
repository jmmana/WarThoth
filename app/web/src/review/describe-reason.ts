import type { Reason } from '../api/types';
import { describeFieldPath } from './describe-field-path';
import { formatAmount } from '../format/format-amount';

/** One review reason in plain words, with the JSON Pointer of the field to look at. */
export function describeReason(reason: Reason): { text: string; path: string | null } {
  const path = reason.path ?? null;
  const field = path === null ? 'un dato' : describeFieldPath(path);
  switch (reason.code) {
    case 'arithmetic_mismatch':
      return {
        text: `La suma no cuadra en ${field}: calculado ${formatAmount(reason.expected ?? null)}, leído ${formatAmount(reason.observed ?? null)}.`,
        path,
      };
    case 'missing_essential':
      return {
        text: path === '/lines' ? 'No hay ninguna línea de detalle. Agregue al menos una.' : `Falta un dato obligatorio: ${field}.`,
        path,
      };
    case 'missing_issuer_id':
      return { text: 'No se leyó el NIT o identificación del emisor. Escríbalo, o apruebe con un motivo si la factura no lo trae.', path };
    case 'issuer_is_tax_authority':
      return { text: 'Se leyó como emisor a la entidad de impuestos. Escriba el nombre y la identificación de quien vende.', path };
    case 'country_mismatch':
      return { text: 'El país indicado no coincide con el de la factura.', path: null };
    case 'value_not_normalized':
      return { text: `Se leyó algo en ${field}, pero no se pudo interpretar. Compárelo con el documento.`, path };
    case 'total_not_verifiable':
      return { text: 'No hay datos suficientes para comprobar el total. Compárelo con el documento.', path };
    case 'contract_error': {
      // The detail is a validator message in English; only its pointer is shown.
      const at = /^(\/[A-Za-z0-9_/]*):/.exec(reason.detail ?? '')?.[1] ?? null;
      const pointer = at === '/' ? null : at;
      return {
        text: pointer
          ? `El valor de ${describeFieldPath(pointer)} no tiene el formato esperado.`
          : 'La lectura está incompleta o no tiene el formato esperado.',
        path: pointer,
      };
    }
    case 'several_pdfs':
      return { text: 'El ZIP trae varios PDF: confirma cuál corresponde a esta factura.', path: null };
    case 'answer_cut':
      return { text: 'La lectura quedó cortada: pueden faltar líneas o datos del final.', path: null };
    case 'rejected_by_checks':
      return { text: 'Las comprobaciones automáticas no aceptaron el documento. Revíselo completo.', path: null };
    default:
      return { text: 'Hay un aviso de revisión. Compare el documento completo con lo leído.', path };
  }
}
