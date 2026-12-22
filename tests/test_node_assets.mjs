// Node tests for helper modules shipped in skills/*/assets/*.mjs. Run: node tests/test_node_assets.mjs
import assert from 'node:assert/strict';
import { createHmac } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', 'skills');
const results = [];
const t = async (name, fn) => { try { await fn(); results.push(['PASS', name]); } catch (e) { results.push(['FAIL', name + ': ' + e.message]); } };

const api = await import(path.join(root, 'wm-backend-api-design/assets/api-helpers.mjs'));
await t('api: problem() is RFC 9457 shaped', () => {
  const r = api.problem({ status: 422, errors: [{ field: 'email', message: 'invalid' }] });
  const b = JSON.parse(r.body);
  assert.equal(r.headers['content-type'], 'application/problem+json; charset=utf-8');
  assert.equal(b.title, 'Unprocessable Content'); assert.equal(b.status, 422); assert.equal(b.errors[0].field, 'email');
  assert.ok(!('stack' in b));
});
await t('api: cursor round-trip and tamper detection', () => {
  const c = api.encodeCursor({ id: 42, t: '2026-12-01' }, 's3cret');
  assert.deepEqual(api.decodeCursor(c, 's3cret'), { id: 42, t: '2026-12-01' });
  assert.equal(api.decodeCursor(c.replace(/.$/, 'x'), 's3cret'), null);
  assert.equal(api.decodeCursor(c, 'wrong'), null);
  assert.equal(api.decodeCursor('not-base64!!', undefined), null);
});
await t('api: CORS allowlist, no wildcard with credentials', () => {
  const ok = api.corsHeaders('https://app.test', ['https://app.test'], { credentials: true });
  assert.equal(ok['access-control-allow-origin'], 'https://app.test'); assert.equal(ok['access-control-allow-credentials'], 'true');
  assert.equal(api.corsHeaders('https://evil.test', ['https://app.test'])['access-control-allow-origin'], undefined);
  assert.throws(() => api.corsHeaders('https://a.test', ['*'], { credentials: true }));
});
await t('api: rate limiter blocks then resets next window', () => {
  let now = 0; const rl = api.createRateLimiter({ limit: 2, windowMs: 1000, now: () => now });
  assert.equal(rl('ip').ok, true); assert.equal(rl('ip').ok, true);
  const third = rl('ip'); assert.equal(third.ok, false); assert.ok(third.retryAfterSec >= 1);
  now = 1500; assert.equal(rl('ip').ok, true);
});
await t('api: idempotency runs once, concurrent callers share the result', async () => {
  const idem = api.createIdempotency(); let calls = 0;
  const f = async () => { calls++; await new Promise((r) => setTimeout(r, 20)); return { id: calls }; };
  const [a, b] = await Promise.all([idem('k1', f), idem('k1', f)]);
  assert.equal(calls, 1); assert.deepEqual(a, b);
});
await t('api: HMAC verification uses the raw body', () => {
  const raw = '{"a":1}'; const sig = createHmac('sha256', 'whsec').update(raw).digest('hex');
  assert.equal(api.verifyHmacSignature(raw, sig, 'whsec'), true);
  assert.equal(api.verifyHmacSignature('{"a": 1}', sig, 'whsec'), false);
  assert.equal(api.verifyHmacSignature(raw, 'short', 'whsec'), false);
});

// optional modules (added by other skills); skipped when absent
import fs from 'node:fs';
import { pathToFileURL } from 'node:url';
const testsDir = path.dirname(fileURLToPath(import.meta.url));
for (const [rel, runner] of [['wm-auth-and-identity/assets/auth-helpers.mjs', 'auth'], ['wm-payments-and-commerce/assets/commerce-helpers.mjs', 'commerce'], ['wm-security-hardening/assets/security-helpers.mjs', 'security'], ['wm-services-and-integrations/assets/form-handler.mjs', 'services']]) {
  const p = path.join(root, rel);
  const tf = path.join(testsDir, `node_assets_${runner}.mjs`);
  if (!fs.existsSync(p) || !fs.existsSync(tf)) continue;
  const mod = await import(pathToFileURL(p).href);
  const tests = await import(pathToFileURL(tf).href);
  await tests.run(mod, t, assert);
}
for (const [s, n] of results) console.log(s.padEnd(5), n);
const bad = results.filter((r) => r[0] === 'FAIL').length;
console.log(`\n${results.length - bad} passed, ${bad} failed`);
process.exit(bad ? 1 : 0);
