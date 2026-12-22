import type { DocumentPage } from '../api/types';

/** Tells whether something is still queued or being read, which is when the list refreshes itself. */
export function hasPendingDocuments(page: Pick<DocumentPage, 'items' | 'counts'>): boolean {
  if ((page.counts.queued ?? 0) + (page.counts.processing ?? 0) > 0) return true;
  return page.items.some((item) => item.status === 'queued' || item.status === 'processing');
}
