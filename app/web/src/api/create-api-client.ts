import { ApiError } from './api-error';
import { buildDocumentQuery } from './build-document-query';
import { parseApiError } from './parse-api-error';
import type { ApiClient, DocumentDetail, DocumentPage, DocumentSummary, Health } from './types';

const writeHeaders = { 'X-WarThoth-Request': '1' };

/** Creates the same-origin client; `onUnauthorized` runs on every 401. */
export function createApiClient(onUnauthorized: () => void = () => {}): ApiClient {
  const fail = (status: number, body: string): ApiError => {
    if (status === 401) onUnauthorized();
    return parseApiError(status, body);
  };

  const send = async (method: string, path: string, body?: unknown): Promise<Response> => {
    let response: Response;
    try {
      response = await fetch(path, {
        method,
        credentials: 'same-origin',
        headers: {
          ...(method === 'GET' ? {} : writeHeaders),
          ...(body === undefined ? {} : { 'Content-Type': 'application/json' }),
        },
        ...(body === undefined ? {} : { body: JSON.stringify(body) }),
      });
    } catch {
      throw new ApiError(0, 'network_error', '');
    }
    if (!response.ok) throw fail(response.status, await response.text());
    return response;
  };

  const read = async <T>(method: string, path: string, body?: unknown): Promise<T> =>
    (await (await send(method, path, body)).json()) as T;

  const documentPath = (id: string): string => `/v1/documents/${encodeURIComponent(id)}`;

  return {
    createSession: async (code) => void (await send('POST', '/v1/session', { code })),
    deleteSession: async () => void (await send('DELETE', '/v1/session')),
    getHealth: () => read<Health>('GET', '/v1/health'),
    // XMLHttpRequest, because fetch cannot report upload progress.
    uploadDocument: (file, onProgress) =>
      new Promise<DocumentSummary>((resolve, reject) => {
        const request = new XMLHttpRequest();
        request.open('POST', '/v1/documents');
        request.setRequestHeader('X-WarThoth-Request', '1');
        request.upload.onprogress = (event) => {
          if (event.lengthComputable) onProgress?.(event.loaded / event.total);
        };
        request.onerror = () => reject(new ApiError(0, 'network_error', ''));
        request.onabort = request.onerror;
        request.onload = () => {
          if (request.status !== 200 && request.status !== 202) {
            reject(fail(request.status, request.responseText));
            return;
          }
          try {
            resolve(JSON.parse(request.responseText) as DocumentSummary);
          } catch {
            reject(new ApiError(request.status, 'unexpected_response', ''));
          }
        };
        const form = new FormData();
        form.append('file', file);
        request.send(form);
      }),
    listDocuments: (query = {}) => read<DocumentPage>('GET', `/v1/documents${buildDocumentQuery(query)}`),
    getDocument: (id) => read<DocumentDetail>('GET', documentPath(id)),
    getPageImageUrl: (id, page) => `${documentPath(id)}/pages/${page}`,
    retryDocument: async (id) => void (await send('POST', `${documentPath(id)}/retry`)),
    createRevision: (id, input) => read<DocumentDetail>('POST', `${documentPath(id)}/revisions`, input),
    createDecision: (id, input) => read<DocumentDetail>('POST', `${documentPath(id)}/decisions`, input),
    deleteDocument: async (id) => void (await send('DELETE', documentPath(id))),
    exportDocument: async (id) => (await send('GET', `${documentPath(id)}/export`)).blob(),
    exportCsv: async () => (await send('GET', '/v1/export?format=csv')).blob(),
  };
}
