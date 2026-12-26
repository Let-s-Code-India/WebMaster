export async function run(m, t, assert) {
  await t('security: CSP is strict by default and carries the nonce', () => {
    const n = m.generateNonce(); const csp = m.buildCsp({ nonce: n, connect: ['https://api.example.test'] });
    for (const must of ["default-src 'self'", `'nonce-${n}'`, "object-src 'none'", "frame-ancestors 'none'", "base-uri 'self'", 'https://api.example.test', 'upgrade-insecure-requests']) assert.ok(csp.includes(must), must);
    assert.ok(!csp.includes("'unsafe-inline'")); assert.ok(!csp.includes('*'));
    assert.notEqual(m.generateNonce(), m.generateNonce());
  });
  await t('security: headers include nosniff, HSTS, referrer and permissions policy', () => {
    const h = m.securityHeaders({ nonce: 'abc' });
    for (const k of ['content-security-policy', 'strict-transport-security', 'x-content-type-options', 'referrer-policy', 'permissions-policy']) assert.ok(h[k], k);
    assert.equal(h['x-content-type-options'], 'nosniff');
  });
  await t('security: escapeHtml neutralises markup and quotes', () => {
    assert.equal(m.escapeHtml('<img src=x onerror="alert(1)">'), '&lt;img src=x onerror=&quot;alert(1)&quot;&gt;');
  });
  await t('security: private address detection (IPv4, IPv6, mapped)', () => {
    for (const ip of ['127.0.0.1', '10.1.2.3', '172.16.0.1', '172.31.255.255', '192.168.1.1', '169.254.169.254', '100.64.0.1', '0.0.0.0', '::1', 'fd00::1', 'fe80::1', '::ffff:127.0.0.1']) assert.equal(m.isPrivateAddress(ip), true, ip);
    for (const ip of ['8.8.8.8', '1.1.1.1', '172.32.0.1', '203.0.113.9', '2606:4700:4700::1111']) assert.equal(m.isPrivateAddress(ip), false, ip);
  });
  await t('security: validateOutboundUrl blocks SSRF vectors and honours allowlists', () => {
    assert.equal(m.validateOutboundUrl('https://api.example.com/v1').hostname, 'api.example.com');
    for (const bad of ['http://example.com', 'file:///etc/passwd', 'https://localhost/admin', 'https://127.0.0.1/', 'https://169.254.169.254/latest/meta-data', 'https://[::1]/', 'https://user:pw@example.com/', 'https://2130706433/', 'https://db.internal/', 'ftp://x.test', 'not a url'])
      assert.throws(() => m.validateOutboundUrl(bad), bad);
    assert.throws(() => m.validateOutboundUrl('https://evil.test/', { allowedHosts: ['example.com'] }));
    assert.ok(m.validateOutboundUrl('https://cdn.example.com/x', { allowedHosts: ['example.com'] }));
    assert.ok(m.validateOutboundUrl('http://example.com/x', { allowHttp: true }));
  });
  await t('security: sanitizeFilename removes paths and control characters', () => {
    for (const bad of ['../../etc/passwd', 'a/b\\c.png', '.htaccess', 'x\u0000.png', '']) { const s = m.sanitizeFilename(bad); assert.ok(!/[\\/\u0000]/.test(s) && !s.startsWith('.') && s.length > 0, bad + ' -> ' + s); }
  });
}
