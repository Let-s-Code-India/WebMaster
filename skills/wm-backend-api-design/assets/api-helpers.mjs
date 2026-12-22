// Web Master API helpers: framework-agnostic building blocks (Node 18+, ES module, no dependencies).
// problem(): RFC 9457 error responses.  encodeCursor/decodeCursor(): opaque (optionally signed) pagination cursors.
// corsHeaders(): allowlist CORS that never combines "*" with credentials.  createRateLimiter(): in-memory fixed window.
// createIdempotency(): in-memory idempotent execution (use a database unique key in production).
// verifyHmacSignature(): timing-safe webhook signature check on the RAW body.

import { createHmac, randomUUID, timingSafeEqual } from 'node:crypto';

const TITLES = { 400: 'Bad Request', 401: 'Unauthorized', 403: 'Forbidden', 404: 'Not Found', 409: 'Conflict', 413: 'Payload Too Large',
  415: 'Unsupported Media Type', 422: 'Unprocessable Content', 429: 'Too Many Requests', 500: 'Internal Server Error', 503: 'Service Unavailable' };

/** RFC 9457 problem details. `errors` is for field-level validation messages: [{ field, message }]. Never put stack traces here. */
export function problem({ status = 500, title, detail, type = 'about:blank', instance, errors, extra = {} } = {}) {
  const body = { type, title: title ?? TITLES[status] ?? 'Error', status, ...(detail ? { detail } : {}), ...(instance ? { instance } : {}), ...(errors ? { errors } : {}), ...extra };
  return { status, headers: { 'content-type': 'application/problem+json; charset=utf-8', 'cache-control': 'no-store' }, body: JSON.stringify(body) };
}

const b64u = (buf) => Buffer.from(buf).toString('base64url');
const sign = (payload, secret) => createHmac('sha256', secret).update(payload).digest('base64url');

/** Opaque cursor. With a secret the cursor is signed so clients cannot forge positions. */
export function encodeCursor(obj, secret) {
  const payload = b64u(JSON.stringify(obj));
  return secret ? `${payload}.${sign(payload, secret)}` : payload;
}

export function decodeCursor(cursor, secret) {
  try {
    let payload = cursor;
    if (secret) {
      const [p, sig] = String(cursor).split('.');
      if (!p || !sig) return null;
      const want = Buffer.from(sign(p, secret)); const got = Buffer.from(sig);
      if (want.length !== got.length || !timingSafeEqual(want, got)) return null;
      payload = p;
    }
    const obj = JSON.parse(Buffer.from(payload, 'base64url').toString('utf8'));
    return obj && typeof obj === 'object' ? obj : null;
  } catch { return null; }
}

/** CORS headers for an allowlist of origins. Returns {} when the origin is not allowed (the browser then blocks the response). */
export function corsHeaders(origin, allowlist, { credentials = false, methods = 'GET,POST,PUT,PATCH,DELETE,OPTIONS', headers = 'content-type,authorization,idempotency-key', maxAge = 600 } = {}) {
  if (credentials && allowlist.includes('*')) throw new Error('Never combine wildcard origins with credentials');
  const allowed = allowlist.includes('*') || allowlist.includes(origin);
  const base = { vary: 'Origin' };
  if (!origin || !allowed) return base;
  return { ...base, 'access-control-allow-origin': allowlist.includes('*') ? '*' : origin, 'access-control-allow-methods': methods,
    'access-control-allow-headers': headers, 'access-control-max-age': String(maxAge), ...(credentials ? { 'access-control-allow-credentials': 'true' } : {}) };
}

/** In-memory fixed-window limiter. Use a shared store (Redis or the edge platform's primitive) when you run several instances. */
export function createRateLimiter({ limit = 60, windowMs = 60_000, now = () => Date.now() } = {}) {
  const hits = new Map();
  return (key) => {
    const t = now(); const w = Math.floor(t / windowMs);
    const rec = hits.get(key);
    if (!rec || rec.w !== w) { hits.set(key, { w, n: 1 }); return { ok: true, remaining: limit - 1, retryAfterSec: 0 }; }
    rec.n += 1;
    if (rec.n > limit) return { ok: false, remaining: 0, retryAfterSec: Math.ceil(((w + 1) * windowMs - t) / 1000) };
    return { ok: true, remaining: limit - rec.n, retryAfterSec: 0 };
  };
}

/** Run `fn` at most once per key within the TTL; concurrent callers share the same promise. */
export function createIdempotency({ ttlMs = 24 * 3600_000, now = () => Date.now() } = {}) {
  const store = new Map();
  return (key, fn) => {
    const t = now(); const hit = store.get(key);
    if (hit && hit.exp > t) return hit.p;
    const p = Promise.resolve().then(fn);
    store.set(key, { p, exp: t + ttlMs });
    p.catch(() => store.delete(key));
    return p;
  };
}

/** Verify an HMAC-SHA256 hex signature computed over the raw request body (not the parsed JSON). */
export function verifyHmacSignature(rawBody, signatureHex, secret) {
  const want = Buffer.from(createHmac('sha256', secret).update(rawBody).digest('hex'));
  const got = Buffer.from(String(signatureHex || ''));
  return want.length === got.length && timingSafeEqual(want, got);
}

export const requestId = () => randomUUID();
