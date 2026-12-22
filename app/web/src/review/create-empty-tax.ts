import type { Tax } from '../api/types';

/** A tax with nothing read yet: IVA is preselected, amounts stay null, never zero. */
export function createEmptyTax(): Tax {
  return { code: 'IVA', rate: null, taxable_base: null, amount: null, is_withholding: false };
}
