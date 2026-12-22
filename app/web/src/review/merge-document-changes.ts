/** Puts a person's edits on top of a newer server reading; where both changed the same value, the person's stays. */
export function mergeDocumentChanges<T>(base: T, mine: T, theirs: T): T {
  const isSame = (left: unknown, right: unknown): boolean => JSON.stringify(left) === JSON.stringify(right);
  const isRecord = (value: unknown): value is Record<string, unknown> =>
    typeof value === 'object' && value !== null && !Array.isArray(value);

  const merge = (from: unknown, own: unknown, other: unknown): unknown => {
    if (isSame(from, own)) return other;
    if (isSame(from, other)) return own;
    if (Array.isArray(from) && Array.isArray(own) && Array.isArray(other)) {
      return from.length === own.length && from.length === other.length
        ? own.map((item, index) => merge(from[index], item, other[index]))
        : own;
    }
    if (isRecord(from) && isRecord(own) && isRecord(other)) {
      const names = Object.keys({ ...other, ...own });
      return Object.fromEntries(names.map((name) => [name, merge(from[name], own[name], other[name])]));
    }
    return own;
  };

  return structuredClone(merge(base, mine, theirs)) as T;
}
