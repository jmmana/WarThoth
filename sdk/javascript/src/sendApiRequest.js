import { request } from "node:http";
import { readApiToken } from "./readApiToken.js";
import { RequestRefusedError, RequestTimeoutError, ServiceUnavailableError, WarThothError } from "./warThothErrors.js";

/** Send once to 127.0.0.1 (no retry, redirect or proxy) and return the JSON object or throw. */
export async function sendApiRequest(method, path, { token, port = 8765, timeoutMs, signal }, body, contentType) {
  const headers = { authorization: `Bearer ${await readApiToken(token)}` };
  // "expect" lets the Engine refuse a large file before it is sent, so its 413 is not lost.
  if (body) Object.assign(headers, { "content-type": contentType, "content-length": body.length,
    expect: "100-continue" });
  const deadline = AbortSignal.timeout(timeoutMs);
  const combined = signal ? AbortSignal.any([signal, deadline]) : deadline;
  const { status, retryAfter, text } = await new Promise((resolve, reject) => {
    const fail = () => {
      if (signal?.aborted) reject(signal.reason);
      else reject(deadline.aborted ? new RequestTimeoutError("timeout") : new WarThothError("connection_failed"));
    };
    const options = { host: "127.0.0.1", port, method, path, headers, signal: combined, agent: false };
    let hasAnswer = false;
    const outgoing = request(options, (response) => {
      hasAnswer = true;
      const chunks = [];
      response.on("data", (chunk) => chunks.push(chunk));
      response.on("error", fail);
      response.on("end", () => resolve({ status: response.statusCode,
        retryAfter: response.headers["retry-after"], text: Buffer.concat(chunks).toString("utf8") }));
    });
    // The answer may arrive while the request still fails to be written; the answer wins.
    outgoing.on("error", () => setImmediate(() => hasAnswer || fail()));
    if (!body) {
      outgoing.end();
      return;
    }
    const send = () => {
      clearTimeout(patience);
      if (!hasAnswer && !outgoing.writableEnded) outgoing.end(body);
    };
    const patience = setTimeout(send, 1_000); // For a server that never answers "continue".
    outgoing.on("continue", send);
    outgoing.on("response", () => clearTimeout(patience));
    outgoing.on("close", () => clearTimeout(patience));
  });
  let answer = null;
  try {
    answer = JSON.parse(text);
  } catch {
    // Reported below by status.
  }
  const isObject = answer !== null && typeof answer === "object" && !Array.isArray(answer);
  if (status === 200 && isObject) return answer;
  const Kind = status === 503 ? ServiceUnavailableError
    : status >= 400 && status < 500 ? RequestRefusedError : WarThothError;
  throw new Kind(answer?.error?.code ?? (status === 200 ? "invalid_response" : "unexpected_status"), {
    status, stage: answer?.error?.stage ?? null,
    retryAfter: /^\d+$/.test(retryAfter ?? "") ? Number(retryAfter) : null });
}
