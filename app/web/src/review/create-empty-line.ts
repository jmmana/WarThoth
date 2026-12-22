import type { Line } from '../api/types';

/** A line with every value empty, ready to be typed. */
export function createEmptyLine(): Line {
  return {
    printed_line_number: null, product_code: null, description: null, quantity: null, unit: null,
    unit_price: null, discount: null, taxable_base: null, taxes: [], line_total: null,
  };
}
