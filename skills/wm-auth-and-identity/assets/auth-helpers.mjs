// Web Master auth helpers (Node 18+, ES module, no dependencies). Built on node:crypto.
// Passwords: scrypt with a per-user salt and encoded parameters (Argon2id via a vetted library is the first choice where available). Tokens: random, stored only as a hash.
// Cookies: strict defaults. Redirects: allowlist validation. Prefer a maintained auth library or provider when you can;
// use these when you must implement pieces yourself, and review parameters against current guidance.

import { randomBytes, scrypt as _scrypt, timingSafeEqual, createHash } from 'node:crypto';
import { promisify } from 'node:util';
const scrypt = promisify(_scrypt);

const SCRYPT = { N: 2 ** 16, r: 8, p: 2, keylen: 64, maxmem: 256 * 1024 * 1024 };   // about 64 MiB per hash (OWASP-style scrypt setting); measure and tune on your server

/** Returns "scrypt$N$r$p$<salt b64>$<hash b64>". Store this string in the database. */
export async function hashPassword(password, params = SCRYPT) {
  if (typeof password !== 'string' || password.length < 8 || password.length > 1024) throw new Error('password length out of range');
  const salt = randomBytes(16);
  const dk = await scrypt(password.normalize('NFKC'), salt, params.keylen, { N: params.N, r: params.r, p: params.p, maxmem: params.maxmem });
  return ['scrypt', params.N, params.r, params.p, salt.toString('base64'), dk.toString('base64')].join('$');
}

/** Constant-time verification. Returns { ok, needsRehash }. */
export async function verifyPassword(password, stored, current = SCRYPT) {
  try {
    const [alg, N, r, p, saltB64, hashB64] = String(stored).split('$');
    if (alg !== 'scrypt') return { ok: false, needsRehash: false };
    const salt = Buffer.from(saltB64, 'base64'); const want = Buffer.from(hashB64, 'base64');
    const got = await scrypt(String(password).normalize('NFKC'), salt, want.length, { N: +N, r: +r, p: +p, maxmem: current.maxmem });
    const ok = got.length === want.length && timingSafeEqual(got, want);
    return { ok, needsRehash: ok && (+N < current.N || +r < current.r || +p < current.p) };
  } catch { return { ok: false, needsRehash: false }; }
}

/** 256-bit random token for password reset, email verification, session ids and API keys. Give `token` to the user, store `hash` only. */
export function newToken(bytes = 32) {
  const token = randomBytes(bytes).toString('base64url');
  return { token, hash: hashToken(token) };
}
export const hashToken = (token) => createHash('sha256').update(token).digest('hex');

/** Constant-time comparison of a presented token with a stored hash. */
export function tokenMatches(presentedToken, storedHashHex) {
  const a = Buffer.from(hashToken(String(presentedToken))); const b = Buffer.from(String(storedHashHex));
  return a.length === b.length && timingSafeEqual(a, b);
}

/** Set-Cookie value with safe defaults. Use the __Host- prefix for session cookies (requires Secure, Path=/, no Domain). */
export function sessionCookie(name, value, { maxAgeSec = 60 * 60 * 24 * 7, sameSite = 'Lax', secure = true, httpOnly = true } = {}) {
  if (/[;,\s]/.test(value)) throw new Error('invalid cookie value');
  const parts = [`${name}=${value}`, 'Path=/', `Max-Age=${maxAgeSec}`, `SameSite=${sameSite}`];
  if (secure) parts.push('Secure');
  if (httpOnly) parts.push('HttpOnly');
  return parts.join('; ');
}
export const clearCookie = (name) => `${name}=; Path=/; Max-Age=0; SameSite=Lax; Secure; HttpOnly`;

/** Validate a post-login redirect target: same-site relative paths only, no protocol-relative or backslash tricks. */
export function safeRedirect(target, fallback = '/') {
  if (typeof target !== 'string' || !target.startsWith('/') || target.startsWith('//') || target.includes('\\') || /[\r\n]/.test(target)) return fallback;
  try { const u = new URL(target, 'https://placeholder.invalid'); return u.origin === 'https://placeholder.invalid' ? u.pathname + u.search + u.hash : fallback; } catch { return fallback; }
}

/** Uniform response timing helper to reduce account enumeration on login/reset: always do the same work. */
export async function constantWork(fn, minMs = 250) {
  const t0 = Date.now(); const out = await fn();
  const wait = minMs - (Date.now() - t0); if (wait > 0) await new Promise((r) => setTimeout(r, wait));
  return out;
}
