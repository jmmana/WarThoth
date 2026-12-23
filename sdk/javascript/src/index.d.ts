/** Amount as printed by the Engine: a decimal string, never a binary number. */
export type DecimalString = string;

export interface CallOptions {
  /** Defaults to the content of ~/.warthoth/api-token. */
  token?: string;
  /** The host is always 127.0.0.1. Default 8765. */
  port?: number;
  /** Default 5 000 for health and 300 000 for extraction. */
  timeoutMs?: number;
  /** Stops the waiting, not the work already given to the Engine. */
  signal?: AbortSignal;
}

export interface Health {
  status: string;
  engine_version: string;
  has_reader: boolean;
}

export interface Party {
  name: string | null;
  tax_id: string | null;
}

export interface Tax {
  code: string;
  rate: DecimalString | null;
  taxable_base: DecimalString | null;
  amount: DecimalString | null;
  is_withholding: boolean;
}

export interface Line {
  printed_line_number: string | null;
  product_code: string | null;
  description: string | null;
  quantity: DecimalString | null;
  unit: string | null;
  unit_price: DecimalString | null;
  discount: DecimalString | null;
  taxable_base: DecimalString | null;
  taxes: Tax[];
  line_total: DecimalString | null;
}

/** Schema invoice-extraction v0.1. */
export interface InvoiceDocument {
  schema_version: string;
  family: string;
  header: {
    number: string | null;
    issue_date: string | null;
    due_date: string | null;
    currency: string | null;
    purchase_order_reference: string | null;
  };
  issuer: Party;
  receiver: Party;
  lines: Line[];
  header_taxes: Tax[];
  totals: Record<
    "subtotal" | "discount_total" | "charge_total" | "tax_total" | "withholding_total" | "grand_total",
    DecimalString | null
  >;
  field_states: Record<string, string>;
}

export interface ExtractionResult {
  /** "accepted" or "needs_review"; treat any other value as not accepted. */
  decision: "accepted" | "needs_review" | (string & {});
  reasons: string[];
  failure: null;
  raw_output: string | null;
  is_cut: boolean | null;
  document: InvoiceDocument | null;
  checks: Record<string, unknown> | null;
  metadata: Record<string, unknown>;
}

export function checkHealth(options?: CallOptions): Promise<Health>;
export function extractDocument(path: string, options?: CallOptions): Promise<ExtractionResult>;

export class WarThothError extends Error {
  code: string;
  status: number | null;
  stage: string | null;
  retryAfter: number | null;
}
export class RequestRefusedError extends WarThothError {}
export class ServiceUnavailableError extends WarThothError {}
export class RequestTimeoutError extends WarThothError {}
