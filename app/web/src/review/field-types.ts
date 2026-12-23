/** Types shared by the amount, date and change helpers. */

export type FieldKind = 'text' | 'amount' | 'date' | 'currency';

/** What a person's typing was understood as; `error` means it cannot be saved. */
export type ParsedInput = { value: string | null; error?: string; note?: string };

export type DocumentChange = {
  path: string;
  label: string;
  before: string;
  after: string;
  kind: 'changed' | 'added' | 'removed';
};
