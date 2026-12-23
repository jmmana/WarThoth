import type { ApiClient } from '../api/types';

/** What the shell hands to the review screen. */
export type ReviewOptions = {
  documentId: string;
  client: ApiClient;
  onClose(): void;
  onNavigate(direction: -1 | 1): void;
};

/** `src/review/mount-review.ts` exports `mountReview` with this shape; it returns its cleanup. */
export type MountReview = (host: HTMLElement, options: ReviewOptions) => () => void;
