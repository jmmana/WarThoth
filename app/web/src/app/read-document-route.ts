/** Returns the document id of a `#/documento/{id}` address, or `null` for the inbox. */
export function readDocumentRoute(hash: string): string | null {
  const match = /^#\/documento\/([^/]+)$/.exec(hash);
  if (!match?.[1]) return null;
  try {
    return decodeURIComponent(match[1]);
  } catch {
    return null;
  }
}
