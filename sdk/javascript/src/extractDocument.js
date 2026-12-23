import { randomBytes } from "node:crypto";
import { readFile } from "node:fs/promises";
import { sendApiRequest } from "./sendApiRequest.js";

/** POST /v1/extractions: send one invoice file, with its two-letter country if known; amounts are decimal strings. */
export async function extractDocument(path, { country, ...options } = {}) {
  const boundary = randomBytes(16).toString("hex");
  // The Engine ignores the file name, so the real one is never sent.
  const body = Buffer.concat([
    Buffer.from(`--${boundary}\r\nContent-Disposition: form-data; name="file"; filename="upload"\r\n`
      + "Content-Type: application/octet-stream\r\n\r\n"),
    await readFile(path),
    Buffer.from(country ? `\r\n--${boundary}\r\nContent-Disposition: form-data; name="country"\r\n\r\n${country}` : ""),
    Buffer.from(`\r\n--${boundary}--\r\n`),
  ]);
  return sendApiRequest("POST", "/v1/extractions", { timeoutMs: 300_000, ...options }, body,
    `multipart/form-data; boundary=${boundary}`);
}
