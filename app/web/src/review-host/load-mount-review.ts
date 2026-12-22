import type { MountReview } from './review-types';

// A glob resolves to nothing while the review screen does not exist, so the shell still builds.
const modules = import.meta.glob<{ mountReview: MountReview }>('../review/mount-review.ts');

/** Loads the review screen, or `null` when this build does not include it. */
export async function loadMountReview(): Promise<MountReview | null> {
  const load = modules['../review/mount-review.ts'];
  return load ? (await load()).mountReview : null;
}
