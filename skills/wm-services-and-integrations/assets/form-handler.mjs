// Web Master contact/lead form handler (Node 18+, ES module, Web Request/Response API, no dependencies).
// Works in serverless functions, edge runtimes and framework route handlers. Provide `send` (your email/CRM call).
// Defences: Origin allowlist, body size limit, schema validation, header-injection rejection, honeypot, minimum fill time,
// per-IP rate limit, generic errors. Add a CAPTCHA or bot-detection token check in `send` if spam persists.

const json = (status, body, headers = {}) => new Response(JSON.stringify(body), { status, headers: { 'content-type': status >= 400 ? 'application/problem+json' : 'application/json', 'cache-control': 'no-store', ...headers } });
const problem = (status, title, errors) => json(status, { type: 'about:blank', title, status, ...(errors ? { errors } : {}) });
const EMAIL = /^[^\s@\r\n]{1,64}@[^\s@\r\n]{1,255}\.[^\s@\r\n]{2,}$/;

/**
 * fields: { name: { max: 100 }, email: { type: 'email' }, message: { max: 5000, multiline: true } }  (required by default)
 * rateLimit: (key) => ({ ok, retryAfterSec })  e.g. createRateLimiter() from the api-helpers module in the wm-backend-api-design skill
 */
export function createFormHandler({ fields, send, allowedOrigins = [], honeypot = 'website', minFillMs = 2000, maxBytes = 20_000, rateLimit, getKey } = {}) {
  if (!fields || typeof send !== 'function') throw new Error('fields and send are required');
  return async function handle(req) {
    if (req.method !== 'POST') return problem(405, 'Method Not Allowed');
    const origin = req.headers.get('origin');
    if (allowedOrigins.length && (!origin || !allowedOrigins.includes(origin))) return problem(403, 'Forbidden');
    const len = Number(req.headers.get('content-length') || 0);
    if (len > maxBytes) return problem(413, 'Payload Too Large');
    if (rateLimit) {
      const key = getKey ? getKey(req) : (req.headers.get('x-forwarded-for') || 'unknown').split(',')[0].trim();
      const r = rateLimit(key);
      if (!r.ok) return json(429, { type: 'about:blank', title: 'Too Many Requests', status: 429 }, { 'retry-after': String(r.retryAfterSec) });
    }
    let raw;
    try { raw = await req.text(); } catch { return problem(400, 'Bad Request'); }
    if (raw.length > maxBytes) return problem(413, 'Payload Too Large');
    let data;
    try {
      const ct = req.headers.get('content-type') || '';
      data = ct.includes('application/json') ? JSON.parse(raw) : Object.fromEntries(new URLSearchParams(raw));
    } catch { return problem(400, 'Bad Request'); }
    if (!data || typeof data !== 'object') return problem(400, 'Bad Request');
    // bots: silently accept and discard so they get no signal
    if (data[honeypot]) return json(200, { ok: true });
    const started = Number(data._t || 0);
    if (minFillMs && started && Date.now() - started < minFillMs) return json(200, { ok: true });
    const clean = {}, errors = [];
    for (const [name, rule] of Object.entries(fields)) {
      const v = data[name];
      if (typeof v !== 'string' || !v.trim()) { if (rule.optional) continue; errors.push({ field: name, message: 'Required' }); continue; }
      const s = v.trim();
      if (s.length > (rule.max ?? 200)) { errors.push({ field: name, message: `Maximum ${rule.max ?? 200} characters` }); continue; }
      if (!rule.multiline && /[\r\n]/.test(s)) { errors.push({ field: name, message: 'Line breaks are not allowed' }); continue; }
      if (rule.type === 'email' && !EMAIL.test(s)) { errors.push({ field: name, message: 'Enter a valid email address' }); continue; }
      clean[name] = s;
    }
    if (errors.length) return problem(422, 'Validation failed', errors);
    try { await send(clean, req); } catch { return problem(502, 'Could not send the message. Please try again later.'); }
    return json(200, { ok: true });
  };
}
