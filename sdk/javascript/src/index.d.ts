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

export interface ExtractOptions extends CallOptions {
  /** Two-letter country of the invoice, such as "CO"; detected when omitted. */
  country?: string;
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
  type: "vat" | "consumption" | "withholding" | "other";
  /** Local name, such as "IVA"; null when unknown. */
  name: string | null;
  rate: DecimalString | null;
  taxable_base: DecimalString | null;
  amount: DecimalString | null;
}

export interface Line {
  line_number: string | null;
  product_code: string | null;
  description: string | null;
  quantity: DecimalString | null;
  unit: string | null;
  unit_price: DecimalString | null;
  discount: DecimalString | null;
  taxable_base: DecimalString | null;
  total: DecimalString | null;
  taxes: Tax[];
}

/** Schema invoice v1.0, the same for every country. */
export interface Invoice {
  schema_version: "1.0";
  country: string | null;
  document_type: "invoice" | "credit_note" | "debit_note";
  number: string | null;
  issue_date: string | null;
  due_date: string | null;
  currency: string | null;
  purchase_order_reference: string | null;
  issuer: Party;
  receiver: Party;
  lines: Line[];
  taxes: Tax[];
  totals: Record<"subtotal" | "discount" | "charges" | "tax" | "withholding" | "total", DecimalString | null>;
  /** Fields only this country uses, such as cufe for CO. */
  country_fields: Record<string, string | null>;
}

/** Why a person must look; path uses the names of Invoice. */
export interface Reason {
  code: string;
  path?: string;
  detail?: string;
  expected?: string;
  observed?: string;
}

export interface ExtractionResult {
  /** "accepted" or "needs_review"; treat any other value as not accepted. */
  decision: "accepted" | "needs_review" | (string & {});
  reasons: Reason[];
  failure: null;
  invoice: Invoice | null;
  metadata: Record<string, unknown>;
}

export function checkHealth(options?: CallOptions): Promise<Health>;
export function extractDocument(path: string, options?: ExtractOptions): Promise<ExtractionResult>;

export class WarThothError extends Error {
  code: string;
  status: number | null;
  stage: string | null;
  retryAfter: number | null;
}
export class RequestRefusedError extends WarThothError {}
export class ServiceUnavailableError extends WarThothError {}
export class RequestTimeoutError extends WarThothError {}
