import { ApiError } from './api-error';

/** Builds an ApiError from a status and a response body of the contract's error shape. */
export function parseApiError(status: number, body: string): ApiError {
  try {
    const { error } = JSON.parse(body) as { error?: { code?: unknown; message?: unknown } };
    if (typeof error?.code === 'string') {
      return new ApiError(status, error.code, typeof error.message === 'string' ? error.message : '');
    }
  } catch {
    // The body is not JSON; fall through to the generic error.
  }
  return new ApiError(status, 'unexpected_response', '');
}
