import { ApiError } from '../api/api-error';

const messagesByCode: Record<string, string> = {
  network_error: 'No hay conexión con WarThoth. Compruebe que el programa siga abierto.',
  revision_conflict: 'El documento cambió mientras trabajaba. Vuelva a abrirlo.',
  not_approved: 'El documento todavía no está aprobado.',
};

const messagesByStatus: Record<number, string> = {
  401: 'La sesión terminó.',
  404: 'El documento ya no existe.',
  409: 'La acción no se puede hacer en el estado actual del documento.',
  413: 'El archivo es demasiado grande.',
  415: 'El tipo de archivo no está admitido.',
  422: 'El archivo o los datos no son válidos.',
};

/** Turns any failure into a plain Spanish sentence. */
export function describeError(error: unknown): string {
  if (!(error instanceof ApiError)) return 'Ocurrió un error inesperado.';
  const message = messagesByCode[error.code] ?? messagesByStatus[error.status];
  if (message) return message;
  return error.message || `El servidor no pudo completar la acción (error ${error.status}).`;
}
