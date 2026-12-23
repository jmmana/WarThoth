import { sendApiRequest } from "./sendApiRequest.js";

/** GET /v1/health: status, engine_version and has_reader of the running Engine. */
export function checkHealth(options = {}) {
  return sendApiRequest("GET", "/v1/health", { timeoutMs: 5_000, ...options });
}
