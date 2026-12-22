import type { Status } from '../api/types';

/** Name, symbol, tone and plain explanation of every status, in filter order. */
export const statusPresentations: Record<Status, { label: string; symbol: string; tone: string; help: string }> = {
  queued: { label: 'En cola', symbol: '…', tone: 'neutral', help: 'Espera su turno para ser leída.' },
  processing: { label: 'Leyendo', symbol: '↻', tone: 'info', help: 'Se está leyendo en este momento.' },
  needs_review: { label: 'Por revisar', symbol: '!', tone: 'warning', help: 'Hay datos que una persona debe revisar.' },
  accepted: {
    label: 'Verificada', symbol: '✓', tone: 'info',
    help: 'Pasó las comprobaciones automáticas. Ninguna persona la ha aprobado todavía.',
  },
  failed: { label: 'Falló', symbol: '✕', tone: 'danger', help: 'No se pudo leer. Puede reintentar.' },
  approved: { label: 'Aprobada', symbol: '★', tone: 'success', help: 'Una persona la aprobó.' },
  returned: { label: 'Devuelta', symbol: '↩', tone: 'danger', help: 'Una persona la devolvió.' },
};
