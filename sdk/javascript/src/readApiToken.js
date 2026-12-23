import { readFile } from "node:fs/promises";
import { homedir } from "node:os";
import { join } from "node:path";
import { WarThothError } from "./warThothErrors.js";

/** Return the given token, or the one saved in ~/.warthoth/api-token. */
export async function readApiToken(token) {
  if (token === undefined) {
    try {
      token = await readFile(join(homedir(), ".warthoth", "api-token"), "utf8");
    } catch {
      throw new WarThothError("token_not_found");
    }
  }
  token = token.trim();
  if (!/^[!-~]+$/.test(token)) throw new WarThothError("token_invalid");
  return token;
}
