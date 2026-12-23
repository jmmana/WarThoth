import { describeFieldPath } from './describe-field-path';
import type { Draft, FieldIssue } from './review-types';

/** Typing notes and errors of the rows still in the draft, in form order. */
export function listInputIssues(draft: Draft): (FieldIssue & { path: string; label: string })[] {
  const found: (FieldIssue & { path: string; label: string })[] = [];
  const visit = (value: unknown, path: string): void => {
    if (!value || typeof value !== 'object') return;
    for (const [key, issue] of draft.issues.get(value) ?? []) {
      found.push({ ...issue, path: `${path}/${key}`, label: describeFieldPath(`${path}/${key}`) });
    }
    for (const [key, child] of Object.entries(value)) visit(child, `${path}/${key}`);
  };
  visit(draft.document, '');
  return found;
}
