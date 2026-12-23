/** Review screen over a mocked client with invented data. `?case=f2|xml|long|accepted|conflict` */
import '@warlockcode/warui-themes/tokens.css';
import '../../src/styles.css';
import { ApiError } from '../../src/api/api-error';
import type { ApiClient, DocumentDetail, InvoiceExtraction, Reason } from '../../src/api/types';
import { mountReview } from '../../src/review/mount-review';
import example from '../../../../schemas/invoice-extraction/examples/f2-swapped-line-taxes.json';

const scenario = new URLSearchParams(location.search).get('case') ?? 'f2';
const reading = structuredClone(example) as InvoiceExtraction;
reading.issuer = { name: 'Proveedor Ejemplo', tax_id: '999.999.999' };
reading.receiver = { name: 'Cliente Ejemplo', tax_id: '888.888.888' };
if (scenario === 'long') {
  reading.lines = Array.from({ length: 40 }, (_, index) => ({
    ...structuredClone(reading.lines[index % 2]!),
    product_code: `P-${index + 1}`,
    description: `Producto inventado ${index + 1}`,
  }));
}
const reasons: Reason[] = scenario === 'accepted' ? [] : [
  { code: 'arithmetic_mismatch', path: '/lines/0/taxes/0/amount', expected: '5000', observed: '19000' },
  { code: 'arithmetic_mismatch', path: scenario === 'long' ? '/lines/38/taxable_base' : '/totals/grand_total', expected: '171500', observed: '170000' },
  { code: 'something_new', detail: '<img src=x onerror=alert(1)>' },
];

let detail: DocumentDetail = {
  id: 'doc-1', file_name: scenario === 'xml' ? 'factura-ejemplo.xml' : 'factura-ejemplo.pdf',
  source: scenario === 'xml' ? 'xml' : 'pages', status: scenario === 'accepted' ? 'accepted' : 'needs_review',
  page_count: scenario === 'xml' ? 0 : 2, created_at: '2026-12-22T10:00:00Z', updated_at: '2026-12-22T10:00:00Z',
  revision: 1, reason_count: reasons.length, issuer_name: 'Proveedor Ejemplo', number: reading.header.number,
  issue_date: reading.header.issue_date, currency: 'COP', grand_total: reading.totals.grand_total,
  failure: null, decisions: [], metadata: {},
  revisions: [{ number: 1, author: 'engine', created_at: '2026-12-22T10:00:00Z', reason: null, document: reading, checks: {}, reasons }],
};

const page = (number: number): string => {
  const rows = reading.lines.slice(0, 12).map((line, i) =>
    `<text x="60" y="${330 + i * 34}">${line.description}</text><text x="560" y="${330 + i * 34}" text-anchor="end">${line.quantity} x ${line.unit_price}</text><text x="740" y="${330 + i * 34}" text-anchor="end">${line.line_total}</text>`).join('');
  return `data:image/svg+xml,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="800" height="1100" viewBox="0 0 800 1100" font-family="Helvetica" font-size="18" fill="#111"><rect width="800" height="1100" fill="#fff"/><text x="60" y="90" font-size="30">Proveedor Ejemplo</text><text x="60" y="125">NIT 999.999.999</text><text x="740" y="90" text-anchor="end" font-size="24">FACTURA F-00017</text><text x="60" y="200">Cliente Ejemplo - NIT 888.888.888</text><line x1="60" x2="740" y1="290" y2="290" stroke="#111"/>${rows}<text x="740" y="900" text-anchor="end" font-size="24">TOTAL 171.500,00</text><text x="400" y="1060" text-anchor="middle">Datos inventados - página ${number}</text></svg>`)}`;
};

const log: unknown[] = [];
let hasConflict = scenario === 'conflict';
const answer = async (): Promise<DocumentDetail> => structuredClone(detail);
const client = {
  getDocument: answer,
  getPageImageUrl: (_: string, number: number) => page(number),
  createRevision: async (_: string, input: { expected_revision: number; document: InvoiceExtraction; reason: string }) => {
    log.push(structuredClone(input));
    if (hasConflict) {
      hasConflict = false;
      const other = structuredClone(detail.revisions[0]!.document);
      other.header.purchase_order_reference = 'OC-123';
      other.totals.grand_total = '170000';
      detail.revisions.push({ ...detail.revisions[0]!, number: 2, author: 'user', reason: 'Otra persona', document: other });
      detail.revision = 2;
      throw new ApiError(409, 'revision_conflict', '');
    }
    const number = detail.revision + 1;
    detail.revisions.push({ number, author: 'user', created_at: '2026-12-22T11:00:00Z', reason: input.reason, document: structuredClone(input.document), checks: {}, reasons: reasons.slice(0, 1) });
    detail = { ...detail, revision: number, status: 'needs_review' };
    return answer();
  },
  createDecision: async (_: string, input: { expected_revision: number; decision: 'approved' | 'returned'; reason?: string }) => {
    log.push(input);
    detail.decisions.push({ revision: input.expected_revision, decision: input.decision, reason: input.reason ?? null, created_at: '2026-12-22T12:00:00Z' });
    detail = { ...detail, status: input.decision };
    return answer();
  },
  exportDocument: async () => new Blob(['{}'], { type: 'application/json' }),
  retryDocument: async () => {},
} as unknown as ApiClient;

const app = document.getElementById('app')!;
const header = document.createElement('header');
header.className = 'app-header';
header.textContent = 'WarThoth (arnés de prueba)';
const host = document.createElement('div');
app.append(header, host);
const open = () => mountReview(host, {
  documentId: 'doc-1', client,
  onClose: () => log.push('close'),
  onNavigate: (direction) => log.push(`navigate ${direction}`),
});
let cleanup = open();
Object.assign(window, { harness: { log, remount: () => { cleanup(); cleanup = open(); } } });
