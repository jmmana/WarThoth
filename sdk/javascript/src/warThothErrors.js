/** Any failure of a call: stable code, HTTP status, Engine stage and seconds to wait. */
export class WarThothError extends Error {
  constructor(code, { status = null, stage = null, retryAfter = null } = {}) {
    super(status ? `${code} (status ${status})` : code);
    Object.assign(this, { name: new.target.name, code, status, stage, retryAfter });
  }
}

/** 4xx: the request or the file is not accepted. */
export class RequestRefusedError extends WarThothError {}

/** 503: busy or without a model. */
export class ServiceUnavailableError extends WarThothError {}

/** No answer in time; the Engine may still be working. */
export class RequestTimeoutError extends WarThothError {}
