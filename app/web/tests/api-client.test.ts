import { afterEach, describe, expect, it, vi } from 'vitest';
import { buildDocumentQuery } from '../src/api/build-document-query';
import { createApiClient } from '../src/api/create-api-client';
import { parseApiError } from '../src/api/parse-api-error';

afterEach(() => vi.unstubAllGlobals());

const stubFetch = (response: Response) => {
  const spy = vi.fn(async (_path: string, _options: RequestInit) => response);
  vi.stubGlobal('fetch', spy);
  return spy;
};

describe('api client', () => {
  it('leaves out empty query values', () => {
    expect(buildDocumentQuery({ search: '', limit: 50, status: 'failed' })).toBe('?limit=50&status=failed');
    expect(buildDocumentQuery({})).toBe('');
  });
  it('reads the contract error shape and survives other bodies', () => {
    expect(parseApiError(409, '{"error":{"code":"revision_conflict","message":"x"}}').code).toBe('revision_conflict');
    expect(parseApiError(500, '<html>').code).toBe('unexpected_response');
  });
  it('sends the write header only on writes', async () => {
    const spy = stubFetch(new Response('{}'));
    await createApiClient().getHealth();
    expect(spy.mock.calls[0]?.[1].headers).toEqual({});
    stubFetch(new Response(null, { status: 204 }));
    const write = stubFetch(new Response(null, { status: 204 }));
    await createApiClient().deleteDocument('999.999.999');
    expect(write.mock.calls[0]?.[1].headers).toEqual({ 'X-WarThoth-Request': '1' });
  });
  it('reports an expired session', async () => {
    stubFetch(new Response('{"error":{"code":"unauthorized","message":""}}', { status: 401 }));
    const onUnauthorized = vi.fn();
    await expect(createApiClient(onUnauthorized).listDocuments()).rejects.toMatchObject({ status: 401 });
    expect(onUnauthorized).toHaveBeenCalledOnce();
  });
});
