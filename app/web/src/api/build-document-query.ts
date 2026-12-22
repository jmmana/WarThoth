import type { DocumentQuery } from './types';

/** Builds the query string of the document list, leaving out empty values. */
export function buildDocumentQuery(query: DocumentQuery): string {
  const parameters = new URLSearchParams();
  for (const [name, value] of Object.entries(query)) {
    if (value !== undefined && value !== '') parameters.set(name, String(value));
  }
  const text = parameters.toString();
  return text ? `?${text}` : '';
}
