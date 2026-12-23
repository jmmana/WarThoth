import type { DocumentDetail } from '../api/types';
import { createButton } from '../dom/create-button';
import { createElement } from '../dom/create-element';

/** The JSON of the latest saved revision, with the download of the approved one. */
export function renderJsonPanel(detail: DocumentDetail, hasUnsavedChanges: boolean, onDownload: () => void): HTMLElement {
  const latest = detail.revisions.at(-1);
  const isApproved = detail.status === 'approved';
  const download = createButton('Descargar JSON aprobado', onDownload);
  download.toggleAttribute('disabled', !isApproved);
  return createElement('div', { className: 'rv-json' }, [
    createElement('p', {
      className: 'rv-muted',
      text: `Versión ${latest?.number ?? '—'} guardada${hasUnsavedChanges ? '; no incluye los cambios sin guardar' : ''}.${
        isApproved ? '' : ' La descarga se habilita al aprobar.'
      }`,
    }),
    download,
    createElement('pre', { text: latest ? JSON.stringify(latest.document, null, 2) : '', attributes: { tabindex: '0' } }),
  ]);
}
