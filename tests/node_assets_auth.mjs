import { createHash } from 'node:crypto';
export async function run(mod, t, assert) {
  await t('auth: password hash verifies, wrong password fails, salts differ', async () => {
    const h1 = await mod.hashPassword('correct horse battery staple'); const h2 = await mod.hashPassword('correct horse battery staple');
    assert.notEqual(h1, h2); assert.ok(h1.startsWith('scrypt$'));
    assert.equal((await mod.verifyPassword('correct horse battery staple', h1)).ok, true);
    assert.equal((await mod.verifyPassword('wrong password here', h1)).ok, false);
    assert.equal((await mod.verifyPassword('x', 'garbage')).ok, false);
  });
  await t('auth: weaker stored parameters request a rehash', async () => {
    const weak = await mod.hashPassword('another long passphrase', { N: 2 ** 14, r: 8, p: 1, keylen: 64, maxmem: 64 * 1024 * 1024 });
    const r = await mod.verifyPassword('another long passphrase', weak);
    assert.equal(r.ok, true); assert.equal(r.needsRehash, true);
  });
  await t('auth: tokens are random, hash-stored and compare in constant time', () => {
    const a = mod.newToken(), b = mod.newToken();
    assert.notEqual(a.token, b.token); assert.equal(a.hash, createHash('sha256').update(a.token).digest('hex'));
    assert.equal(mod.tokenMatches(a.token, a.hash), true); assert.equal(mod.tokenMatches(b.token, a.hash), false);
    assert.ok(a.token.length >= 43);
  });
  await t('auth: session cookie has Secure, HttpOnly, SameSite and rejects bad values', () => {
    const c = mod.sessionCookie('__Host-session', 'abc123');
    for (const f of ['Secure', 'HttpOnly', 'SameSite=Lax', 'Path=/']) assert.ok(c.includes(f), f);
    assert.ok(!c.includes('Domain'));
    assert.throws(() => mod.sessionCookie('s', 'a; b'));
  });
  await t('auth: safeRedirect allows local paths and blocks open redirects', () => {
    assert.equal(mod.safeRedirect('/account?tab=1'), '/account?tab=1');
    for (const bad of ['//evil.test', 'https://evil.test', '/\\evil.test', 'javascript:alert(1)', '/ok\r\nSet-Cookie: x=1', undefined]) assert.equal(mod.safeRedirect(bad, '/'), '/', String(bad));
  });
  await t('auth: constantWork enforces a minimum duration', async () => {
    const t0 = Date.now(); await mod.constantWork(async () => 1, 120); assert.ok(Date.now() - t0 >= 110);
  });
}
