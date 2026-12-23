// Invented data only. Serves dist/ under a strict CSP and answers the routes of app/CONTRACT.md.
// Usage: node tests/mock-server.mjs [port]. Start at /start#demo; set ?mock= through /__mock/{mode}.
import { readFile } from 'node:fs/promises';
import { createServer } from 'node:http';
import { extname, join, normalize } from 'node:path';

const root = new URL('../dist/', import.meta.url).pathname;
const types = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml' };
const csp = "default-src 'self'; img-src 'self' blob:; object-src 'none'; base-uri 'none'; frame-ancestors 'none'";

const summary = (id, file_name, status, extra = {}) => ({
  id, file_name, source: 'pages', status, page_count: 1, created_at: '2026-12-22T10:00:00Z',
  updated_at: '2026-12-22T10:00:00Z', revision: 1, reason_count: 0, issuer_name: 'Proveedor Ejemplo S.A.S.',
  number: `F-000${id}`, issue_date: '2026-12-18', currency: 'COP', grand_total: '171500.00', ...extra,
});
const empty = { issuer_name: null, number: null, issue_date: null, currency: null, grand_total: null };
const seed = () => [
  summary('10', 'factura-en-cola.pdf', 'queued', empty),
  summary('11', 'escaneo-leyendo.png', 'processing', empty),
  summary('12', 'factura-papeleria.pdf', 'needs_review', { reason_count: 2 }),
  summary('13', 'fv-servicios.xml', 'accepted', { source: 'xml', grand_total: '12345678901.50' }),
  summary('14', 'imagen-borrosa.jpg', 'failed', empty),
  summary('15', 'nota-credito-muy-larga-con-un-nombre-que-no-cabe-en-la-columna-2026.pdf', 'approved', {
    issuer_name: 'Distribuidora Inventada de Elementos de Oficina Ltda.', grand_total: '-54000.00',
  }),
  summary('16', 'factura-devuelta.pdf', 'returned', { grand_total: '990000' }),
];
let documents = seed();
let mode = 'normal';
let nextId = 17;

const send = (response, status, body, type = 'application/json') => {
  response.writeHead(status, { 'Content-Type': type, 'Content-Security-Policy': csp, 'Cache-Control': 'no-store' });
  response.end(body === undefined ? '' : type === 'application/json' ? JSON.stringify(body) : body);
};
const fail = (response, status, code) => send(response, status, { error: { code, message: '' } });

createServer(async (request, response) => {
  const url = new URL(request.url, 'http://127.0.0.1');
  const path = url.pathname;
  const chunks = [];
  for await (const chunk of request) chunks.push(chunk);
  const body = Buffer.concat(chunks);

  if (path.startsWith('/__mock/')) {
    mode = path.slice(8);
    documents = mode === 'empty' ? [] : seed();
    return send(response, 204);
  }
  if (!path.startsWith('/v1/')) {
    const file = extname(path) ? normalize(path).replace(/^\/+/, '') : 'index.html';
    try {
      return send(response, 200, await readFile(join(root, file)), types[extname(file)] ?? 'application/octet-stream');
    } catch {
      return fail(response, 404, 'not_found');
    }
  }
  if (request.method !== 'GET' && request.headers['x-warthoth-request'] !== '1') return fail(response, 403, 'forbidden');
  if (path === '/v1/session') {
    if (request.method === 'DELETE') return send(response, 204);
    if (JSON.parse(body.toString()).code !== 'demo') return fail(response, 401, 'invalid_code');
    response.setHeader('Set-Cookie', 'warthoth_session=ok; HttpOnly; SameSite=Strict; Path=/');
    return send(response, 204);
  }
  if (mode === 'expired' || !request.headers.cookie?.includes('warthoth_session=ok')) return fail(response, 401, 'unauthorized');
  if (path === '/v1/health') {
    const is_available = mode !== 'no-reader';
    return send(response, 200, { status: 'ok', engine_version: '0.1.0', reader: { is_available, name: null } });
  }
  if (path === '/v1/export') return send(response, 200, 'archivo;total\n', 'text/csv');
  if (path === '/v1/documents' && request.method === 'POST') {
    const name = /filename="([^"]*)"/.exec(body.toString('latin1'))?.[1] ?? 'archivo';
    if (name.startsWith('roto')) return fail(response, 422, 'invalid_file');
    const existing = documents.find((item) => item.file_name === name);
    if (existing) return send(response, 200, { ...existing, is_duplicate: true });
    const created = summary(String(nextId++), name, 'queued', empty);
    documents.unshift(created);
    return send(response, 202, created);
  }
  if (path === '/v1/documents') {
    if (mode === 'error') return fail(response, 500, 'internal_error');
    const status = url.searchParams.get('status');
    const search = (url.searchParams.get('search') ?? '').toLowerCase();
    const counts = {};
    for (const item of documents) counts[item.status] = (counts[item.status] ?? 0) + 1;
    const matches = documents.filter((item) => (!status || item.status === status)
      && `${item.file_name} ${item.issuer_name} ${item.number}`.toLowerCase().includes(search));
    const size = mode === 'paged' ? 4 : Number(url.searchParams.get('limit') ?? 50);
    const start = Number(url.searchParams.get('cursor') ?? 0);
    const next_cursor = start + size < matches.length ? String(start + size) : null;
    return send(response, 200, { items: matches.slice(start, start + size), next_cursor, counts });
  }
  const [, id, action] = /^\/v1\/documents\/([^/]+)(?:\/(.+))?$/.exec(path) ?? [];
  const found = documents.find((item) => item.id === id);
  if (!found) return fail(response, 404, 'not_found');
  if (request.method === 'DELETE') {
    documents = documents.filter((item) => item !== found);
    return send(response, 204);
  }
  if (action === 'retry') {
    found.status = 'queued';
    return send(response, 202);
  }
  return send(response, 200, { ...found, failure: null, revisions: [], decisions: [], metadata: {} });
}).listen(Number(process.argv[2] ?? 4781), '127.0.0.1', () => console.log('mock listening'));
