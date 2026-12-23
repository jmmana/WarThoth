import type { InvoiceExtraction, Line, Tax } from '../api/types';
import { describeFieldPath } from './describe-field-path';
import type { DocumentChange } from './field-types';
import { formatFieldValue } from './format-field-value';

/** Field by field differences between two readings; rows are matched so one removal is one change. */
export function listDocumentChanges(before: InvoiceExtraction, after: InvoiceExtraction): DocumentChange[] {
  const changes: DocumentChange[] = [];

  const summarize = (row: Line | Tax): string =>
    'code' in row
      ? `${formatFieldValue('code', row.code)} ${formatFieldValue('amount', row.amount)}`
      : `${formatFieldValue('description', row.description)}, total ${formatFieldValue('line_total', row.line_total)}`;

  const compare = (left: unknown, right: unknown, path: string, key: string): void => {
    if (Array.isArray(left) && Array.isArray(right)) {
      compareRows(left as (Line | Tax)[], right as (Line | Tax)[], path);
    } else if (left && right && typeof left === 'object' && typeof right === 'object') {
      for (const name of Object.keys({ ...left, ...right })) {
        if (name === 'field_states') continue;
        compare(
          (left as Record<string, unknown>)[name],
          (right as Record<string, unknown>)[name],
          `${path}/${name}`,
          name,
        );
      }
    } else if ((left ?? null) !== (right ?? null)) {
      changes.push({
        path,
        label: describeFieldPath(path),
        before: formatFieldValue(key, left),
        after: formatFieldValue(key, right),
        kind: 'changed',
      });
    }
  };

  const compareRows = (left: (Line | Tax)[], right: (Line | Tax)[], path: string): void => {
    const leftKeys = left.map((row) => JSON.stringify(row));
    const rightKeys = right.map((row) => JSON.stringify(row));
    // Longest common subsequence of identical rows anchors the pairing.
    const table = Array.from({ length: left.length + 1 }, () => new Array<number>(right.length + 1).fill(0));
    for (let i = left.length - 1; i >= 0; i--) {
      for (let j = right.length - 1; j >= 0; j--) {
        table[i]![j] =
          leftKeys[i] === rightKeys[j]
            ? table[i + 1]![j + 1]! + 1
            : Math.max(table[i + 1]![j]!, table[i]![j + 1]!);
      }
    }
    let i = 0;
    let j = 0;
    let gapLeft: number[] = [];
    let gapRight: number[] = [];
    const flush = (): void => {
      const paired = Math.min(gapLeft.length, gapRight.length);
      for (let k = 0; k < paired; k++) {
        compare(left[gapLeft[k]!], right[gapRight[k]!], `${path}/${gapRight[k]}`, '');
      }
      for (const index of gapLeft.slice(paired)) {
        const at = `${path}/${index}`;
        changes.push({ path: at, label: describeFieldPath(at), before: summarize(left[index]!), after: '(eliminada)', kind: 'removed' });
      }
      for (const index of gapRight.slice(paired)) {
        const at = `${path}/${index}`;
        changes.push({ path: at, label: describeFieldPath(at), before: '(no existía)', after: summarize(right[index]!), kind: 'added' });
      }
      gapLeft = [];
      gapRight = [];
    };
    while (i < left.length || j < right.length) {
      if (i < left.length && j < right.length && leftKeys[i] === rightKeys[j]) {
        flush();
        i++;
        j++;
      } else if (j >= right.length || (i < left.length && table[i + 1]![j]! >= table[i]![j + 1]!)) {
        gapLeft.push(i++);
      } else {
        gapRight.push(j++);
      }
    }
    flush();
  };

  compare(before, after, '', '');
  return changes;
}
