import { describe, expect, it } from 'vitest';
import { readDocumentRoute } from '../src/app/read-document-route';
import { readStartCode } from '../src/app/read-start-code';
import { hasPendingDocuments } from '../src/inbox/has-pending-documents';
import { isSupportedFile } from '../src/inbox/is-supported-file';
import { runEachLimited } from '../src/inbox/run-each-limited';

describe('inbox helpers', () => {
  it('accepts only the supported file types', () => {
    expect(['a.PDF', 'b.png', 'c.jpeg', 'd.jpg', 'e.xml', 'f.ZIP'].every(isSupportedFile)).toBe(true);
    expect(isSupportedFile('a.pdf.exe')).toBe(false);
  });
  it('refreshes only while something is pending', () => {
    expect(hasPendingDocuments({ items: [], counts: { processing: 1 } })).toBe(true);
    expect(hasPendingDocuments({ items: [], counts: { approved: 3 } })).toBe(false);
  });
  it('keeps going after a failure and respects the limit', async () => {
    const done: number[] = [];
    let running = 0;
    let peak = 0;
    await runEachLimited([1, 2, 3, 4, 5], 2, async (item) => {
      peak = Math.max(peak, ++running);
      await Promise.resolve();
      running--;
      if (item === 2) throw new Error('invented');
      done.push(item);
    });
    expect(done.sort()).toEqual([1, 3, 4, 5]);
    expect(peak).toBeLessThanOrEqual(2);
  });
  it('reads the start code and the document route', () => {
    expect(readStartCode('/start', '#abc')).toBe('abc');
    expect(readStartCode('/', '#abc')).toBeNull();
    expect(readDocumentRoute('#/documento/doc%201')).toBe('doc 1');
    expect(readDocumentRoute('#/documento/%')).toBeNull();
  });
});
