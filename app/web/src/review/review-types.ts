/** What the form keeps while a person edits. */
import type { InvoiceExtraction } from '../api/types';

/** What was typed in one field, when it needs an explanation or cannot be saved. */
export type FieldIssue = { raw: string; error?: string; note?: string };

/** Keyed by the draft object that owns the field, so removing rows never moves an issue to another row. */
export type FieldIssues = WeakMap<object, Map<string, FieldIssue>>;

export type Draft = {
  /** Revision the person started from; changes are measured against its document. */
  revision: number;
  base: InvoiceExtraction;
  document: InvoiceExtraction;
  issues: FieldIssues;
};

export type FormContext = {
  draft: Draft;
  onChange(): void;
  /** Rows were added or removed; `focusPath` is where typing should continue. */
  onStructureChange(focusPath: string): void;
};
