export async function run(m, t, assert) {
  const mk = (body, { origin = 'https://site.test', method = 'POST', headers = {}, ct = 'application/json' } = {}) =>
    new Request('https://site.test/api/contact', { method, headers: { origin, 'content-type': ct, ...headers }, body: method === 'GET' ? undefined : (typeof body === 'string' ? body : JSON.stringify(body)) });
  const fields = { name: { max: 50 }, email: { type: 'email' }, message: { max: 500, multiline: true } };
  const good = { name: 'Asha', email: 'asha@example.test', message: 'Hello\nthere' };
  await t('services: valid submission is sent once', async () => {
    const sent = []; const h = m.createFormHandler({ fields, send: async (d) => sent.push(d), allowedOrigins: ['https://site.test'], minFillMs: 0 });
    const r = await h(mk(good)); assert.equal(r.status, 200); assert.equal(sent.length, 1); assert.equal(sent[0].email, 'asha@example.test');
  });
  await t('services: validation errors return 422 with field messages', async () => {
    const h = m.createFormHandler({ fields, send: async () => {}, minFillMs: 0 });
    const r = await h(mk({ name: '', email: 'nope', message: 'x' })); assert.equal(r.status, 422);
    const b = await r.json(); assert.deepEqual(b.errors.map((e) => e.field).sort(), ['email', 'name']);
  });
  await t('services: header injection (CR/LF) is rejected in single-line fields', async () => {
    const h = m.createFormHandler({ fields, send: async () => assert.fail('must not send'), minFillMs: 0 });
    const r = await h(mk({ ...good, name: 'Asha\r\nBcc: victim@example.test' })); assert.equal(r.status, 422);
    const r2 = await h(mk({ ...good, email: 'a@b.test\r\nBcc: x@y.test' })); assert.equal(r2.status, 422);
  });
  await t('services: honeypot and too-fast submissions are silently dropped', async () => {
    let n = 0; const h = m.createFormHandler({ fields, send: async () => { n++; }, minFillMs: 2000 });
    assert.equal((await h(mk({ ...good, website: 'http://spam.test' }))).status, 200);
    assert.equal((await h(mk({ ...good, _t: Date.now() }))).status, 200);
    assert.equal(n, 0);
  });
  await t('services: wrong origin, wrong method, oversized body, rate limit', async () => {
    const h = m.createFormHandler({ fields, send: async () => {}, allowedOrigins: ['https://site.test'], maxBytes: 200, minFillMs: 0, rateLimit: (() => { let c = 0; return () => ({ ok: ++c <= 1, retryAfterSec: 30 }); })() });
    assert.equal((await h(mk(good, { origin: 'https://evil.test' }))).status, 403);
    assert.equal((await h(mk(good, { method: 'GET' }))).status, 405);
    assert.equal((await h(mk({ ...good, message: 'x'.repeat(400) }))).status, 413);
    const r = await h(mk(good)); assert.equal(r.status, 429); assert.equal(r.headers.get('retry-after'), '30');
  });
  await t('services: provider failure returns a generic 502 without internals', async () => {
    const h = m.createFormHandler({ fields, send: async () => { throw new Error('SMTP password rejected for user admin'); }, minFillMs: 0 });
    const r = await h(mk(good)); assert.equal(r.status, 502); const txt = await r.text(); assert.ok(!/SMTP|admin|password/i.test(txt));
  });
  await t('services: urlencoded form posts work', async () => {
    let got; const h = m.createFormHandler({ fields, send: async (d) => { got = d; }, minFillMs: 0 });
    const r = await h(mk('name=Asha&email=asha%40example.test&message=Hi', { ct: 'application/x-www-form-urlencoded' })); assert.equal(r.status, 200); assert.equal(got.name, 'Asha');
  });
}
