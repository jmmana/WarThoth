/** Returns the one-time code of a `/start#CODE` address, or `null`. */
export function readStartCode(pathname: string, hash: string): string | null {
  if (pathname !== '/start' || hash.length < 2) return null;
  return hash.slice(1);
}
