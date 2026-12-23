import { createApiClient } from '../api/create-api-client';
import { createBanner } from '../dom/create-banner';
import { createButton } from '../dom/create-button';
import { createElement } from '../dom/create-element';
import { describeError } from '../format/describe-error';
import { mountInbox, type Inbox } from '../inbox/mount-inbox';
import { loadMountReview } from '../review-host/load-mount-review';
import { createLogo } from '../screens/create-logo';
import { showNoticeScreen } from '../screens/show-notice-screen';
import { readDocumentRoute } from './read-document-route';
import { readStartCode } from './read-start-code';

const REOPEN_TEXT = 'Cierre esta pestaña y vuelva a abrir WarThoth con la dirección que muestra al arrancar.';

/** Opens the session if the address carries a code, then shows the inbox and the review screen. */
export async function startApp(root: HTMLElement): Promise<void> {
  let inbox: Inbox | undefined;
  let closeReview: (() => void) | undefined;
  let isEnded = false;
  let isOpeningSession = false;
  let routeNumber = 0;

  const endSession = (title: string, text: string): void => {
    if (isEnded) return;
    isEnded = true;
    inbox?.dispose();
    closeReview?.();
    document.querySelectorAll('war-alert-dialog').forEach((dialog) => dialog.remove());
    showNoticeScreen(root, title, text);
  };
  const client = createApiClient(() => {
    if (!isOpeningSession) endSession('La sesión terminó', REOPEN_TEXT);
  });

  const code = readStartCode(location.pathname, location.hash);
  if (location.pathname === '/start') history.replaceState(null, '', '/');
  if (code !== null) {
    showNoticeScreen(root, 'Abriendo WarThoth…', 'Un momento.');
    isOpeningSession = true;
    try {
      await client.createSession(code);
    } catch (error) {
      const isUnreachable = error instanceof Error && 'status' in error && error.status === 0;
      endSession(
        isUnreachable ? 'No hay conexión' : 'El código de entrada ya no sirve',
        isUnreachable ? describeError(error) : `El código se usa una sola vez y puede haber vencido. ${REOPEN_TEXT}`,
      );
      return;
    }
    isOpeningSession = false;
  }

  const banner = createBanner('warning');
  const version = createElement('span', { className: 'version' });
  const host = createElement('div', { className: 'review-host' });
  host.hidden = true;

  const openDocument = (documentId: string): void => {
    location.hash = `/documento/${encodeURIComponent(documentId)}`;
  };
  const closeDocument = (): void => {
    history.pushState(null, '', '/');
    void showRoute();
  };

  async function showRoute(): Promise<void> {
    if (isEnded || !inbox) return;
    const current = ++routeNumber;
    const documentId = readDocumentRoute(location.hash);
    const wasReviewing = !host.hidden;
    closeReview?.();
    closeReview = undefined;
    host.replaceChildren();
    host.hidden = documentId === null;
    if (documentId === null) {
      if (wasReviewing) inbox.setIsActive(true);
      return;
    }
    inbox.setIsActive(false);
    try {
      const mountReview = await loadMountReview();
      if (current !== routeNumber || isEnded) return;
      if (!mountReview) {
        host.append(createElement('main', { className: 'notice' }, [
          createElement('p', { text: 'La pantalla de revisión todavía no está incluida en esta versión.' }),
          createButton('Volver a la bandeja', closeDocument, 'primary'),
        ]));
        return;
      }
      closeReview = mountReview(host, {
        documentId,
        client,
        onClose: closeDocument,
        onNavigate: (direction) =>
          void inbox?.findNeighbor(documentId, direction).then((neighbor) => {
            if (neighbor) openDocument(neighbor);
          }),
      });
    } catch {
      host.replaceChildren(createElement('main', { className: 'notice' }, [
        createElement('p', { text: 'No se pudo abrir la revisión.' }),
        createButton('Volver a la bandeja', closeDocument, 'primary'),
      ]));
    }
  }

  const header = createElement('header', { className: 'app-header' }, [
    createLogo(),
    version,
    createButton('Cerrar sesión', () => {
      void client.deleteSession().then(
        () => endSession('Sesión cerrada', REOPEN_TEXT),
        (error) => {
          banner.textContent = describeError(error);
          banner.hidden = false;
        },
      );
    }, 'ghost'),
  ]);

  try {
    const health = await client.getHealth();
    const model = health.reader.is_available ? `Modelo: ${health.reader.name}` : 'sin modelo: solo XML';
    version.textContent = `Motor ${health.engine_version} · ${model}`;
    if (!health.reader.is_available) {
      banner.textContent =
        'No hay un modelo de lectura disponible: por ahora solo se pueden leer archivos XML y ZIP de la DIAN. ' +
        'Los PDF y las imágenes no se podrán leer.';
      banner.hidden = false;
    }
  } catch (error) {
    if (isEnded) return;
    showNoticeScreen(root, 'No se pudo abrir WarThoth', describeError(error),
      createButton('Reintentar', () => location.reload(), 'primary'));
    return;
  }

  inbox = mountInbox(client, openDocument);
  root.replaceChildren(header, banner, inbox.element, host);
  window.addEventListener('hashchange', () => void showRoute());
  window.addEventListener('popstate', () => void showRoute());
  // A file dropped outside the drop zone must not replace the app.
  for (const type of ['dragover', 'drop']) window.addEventListener(type, (event) => event.preventDefault());
  await showRoute();
}
