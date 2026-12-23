/** Wire types of app/CONTRACT.md 0.1 and schemas/invoice-extraction/v0.1.json. */

export type Status =
  | 'queued' | 'processing' | 'accepted' | 'needs_review' | 'failed' | 'approved' | 'returned';

export type Reason = { code: string; path?: string; detail?: string; expected?: string; observed?: string };

export type DocumentSummary = {
  id: string; file_name: string; source: 'xml' | 'pages' | null; status: Status; page_count: number;
  created_at: string; updated_at: string; revision: number; reason_count: number;
  issuer_name: string | null; number: string | null; issue_date: string | null;
  currency: string | null; grand_total: string | null; is_duplicate?: boolean;
};

export type DocumentFamily = 'invoice' | 'credit_note' | 'debit_note';
export type TaxCode = 'IVA' | 'INC' | 'ICA' | 'RET_IVA' | 'RET_FUENTE' | 'RET_ICA' | 'OTHER';
export type FieldState = 'absent' | 'unreadable' | 'not_applicable' | 'not_supported';
export type Party = { name: string | null; tax_id: string | null };

export type Tax = {
  code: TaxCode | null; rate: string | null; taxable_base: string | null; amount: string | null;
  is_withholding: boolean;
};

export type Line = {
  printed_line_number: string | null; product_code: string | null; description: string | null;
  quantity: string | null; unit: string | null; unit_price: string | null; discount: string | null;
  taxable_base: string | null; taxes: Tax[]; line_total: string | null;
};

export type InvoiceExtraction = {
  schema_version: '0.1';
  family: DocumentFamily;
  header: {
    number: string | null; issue_date: string | null; due_date: string | null;
    currency: string | null; purchase_order_reference: string | null;
  };
  issuer: Party;
  receiver: Party;
  lines: Line[];
  header_taxes: Tax[];
  totals: {
    subtotal: string | null; discount_total: string | null; charge_total: string | null;
    tax_total: string | null; withholding_total: string | null; grand_total: string | null;
  };
  field_states: Record<string, FieldState>;
};

export type Revision = {
  number: number; author: 'engine' | 'user'; created_at: string; reason: string | null;
  document: InvoiceExtraction; checks: object; reasons: Reason[];
};

export type DecisionKind = 'approved' | 'returned';
export type Decision = { revision: number; decision: DecisionKind; reason: string | null; created_at: string };

export type DocumentDetail = DocumentSummary & {
  failure: { stage: string; code: string; message: string } | null;
  revisions: Revision[]; decisions: Decision[]; metadata: { cufe?: string | null };
};

export type Health = {
  status: string; engine_version: string; reader: { is_available: boolean; name: string | null };
};

export type DocumentQuery = { status?: Status; search?: string; cursor?: string; limit?: number };

export type DocumentPage = {
  items: DocumentSummary[]; next_cursor: string | null; counts: Partial<Record<Status, number>>;
};

export type RevisionInput = { expected_revision: number; document: InvoiceExtraction; reason: string | null };
export type DecisionInput = { expected_revision: number; decision: DecisionKind; reason?: string };

/** One method per route. Every failure rejects with `ApiError`. */
export interface ApiClient {
  createSession(code: string): Promise<void>;
  deleteSession(): Promise<void>;
  getHealth(): Promise<Health>;
  uploadDocument(file: File, onProgress?: (fraction: number) => void): Promise<DocumentSummary>;
  listDocuments(query?: DocumentQuery): Promise<DocumentPage>;
  getDocument(id: string): Promise<DocumentDetail>;
  /** URL for an `<img src>`; pages start at 1 and the session cookie travels with it. */
  getPageImageUrl(id: string, page: number): string;
  retryDocument(id: string): Promise<void>;
  createRevision(id: string, input: RevisionInput): Promise<DocumentDetail>;
  createDecision(id: string, input: DecisionInput): Promise<DocumentDetail>;
  deleteDocument(id: string): Promise<void>;
  exportDocument(id: string): Promise<Blob>;
  exportCsv(): Promise<Blob>;
}
