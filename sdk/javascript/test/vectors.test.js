import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { once } from "node:events";
import { mkdir, mkdtemp, readFile, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { after, before, test } from "node:test";
import { fileURLToPath } from "node:url";
import * as client from "../src/index.js";

const vectors = fileURLToPath(new URL("../../vectors/", import.meta.url));
const cases = JSON.parse(await readFile(join(vectors, "cases.json"), "utf8"));
const errorTypes = { request_refused: client.RequestRefusedError, service: client.WarThothError,
  service_unavailable: client.ServiceUnavailableError, timeout: client.RequestTimeoutError };
let server;
let port;

before(async () => {
  server = spawn("python3", [join(vectors, "run_fake_server.py")], { stdio: ["ignore", "pipe", "inherit"] });
  const [line] = await once(server.stdout, "data");
  port = Number(line);
});
after(() => server.kill());

test("shared vectors, one request each", async () => {
  for (const { name, operation, token, timeout_seconds: seconds, country, expected_error: expected,
    expected_result: result } of cases) {
    const options = { token, port, timeoutMs: seconds * 1000 };
    const call = operation === "health" ? client.checkHealth(options)
      : client.extractDocument(join(vectors, "sample.xml"), { ...options, country });
    if (expected === null) {
      assert.deepEqual(await call, result, name);
      continue;
    }
    await assert.rejects(call, (error) => {
      assert.equal(error.constructor, errorTypes[expected.type], name);
      assert.deepEqual([error.code, error.status, error.stage, error.retryAfter],
        [expected.code, expected.status, expected.stage, expected.retry_after], name);
      return true;
    });
  }
  const counts = await (await fetch(`http://127.0.0.1:${port}/_counts`)).json();
  assert.deepEqual(counts, Object.fromEntries(cases.map(({ name }) => [name, 1])));
});

test("token file and caller cancellation", async () => {
  const home = await mkdtemp(join(tmpdir(), "warthoth-"));
  const previous = process.env.HOME;
  process.env.HOME = home;
  try {
    await assert.rejects(client.checkHealth({ port }), { code: "token_not_found" });
    await mkdir(join(home, ".warthoth"));
    await writeFile(join(home, ".warthoth", "api-token"), `${cases[0].token}\n`);
    assert.equal((await client.checkHealth({ port })).status, "ok");
    await assert.rejects(client.checkHealth({ port, signal: AbortSignal.abort() }), { name: "AbortError" });
  } finally {
    process.env.HOME = previous;
    await rm(home, { recursive: true });
  }
});
