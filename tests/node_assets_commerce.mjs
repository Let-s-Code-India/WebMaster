import { createHmac } from 'node:crypto';
export async function run(m, t, assert) {
  await t('commerce: toMinor parses exactly and rejects bad input', () => {
    assert.equal(m.toMinor('1499.50'), 149950); assert.equal(m.toMinor('0.1'), 10); assert.equal(m.toMinor('5'), 500);
    assert.equal(m.toMinor('1500', 'JPY'), 1500); assert.equal(m.toMinor('1.234', 'KWD'), 1234);
    for (const bad of ['1.999', '-5', '1e3', 'abc', '', '12.5.1']) assert.throws(() => m.toMinor(bad), bad);
    assert.throws(() => m.toMinor('10.123', 'INR'));
  });
  await t('commerce: formatMoney uses Indian grouping', () => {
    const s = m.formatMoney(123456700); assert.ok(s.includes('12,34,567.00'), s); assert.ok(s.includes('₹'), s);
  });
  await t('commerce: tax split exclusive and inclusive (18 percent)', () => {
    assert.deepEqual(m.splitTax(10000, 1800), { net: 10000, tax: 1800, gross: 11800 });
    assert.deepEqual(m.splitTax(11800, 1800, 'inclusive'), { net: 10000, tax: 1800, gross: 11800 });
    const odd = m.splitTax(9999, 1800, 'inclusive'); assert.equal(odd.net + odd.tax, 9999);
  });
  await t('commerce: totals are exact integers with discount, shipping and tax', () => {
    const r = m.computeTotals([{ unitMinor: 49900, quantity: 2 }, { unitMinor: 19900, quantity: 1 }], { shippingMinor: 4900, discountMinor: m.percentOff(119700, 1000), taxRateBps: 1800 });
    assert.equal(r.subtotal, 119700); assert.equal(r.discount, 11970);
    assert.equal(r.total, r.subtotal - r.discount + r.shipping + r.tax);
    for (const v of Object.values(r)) assert.ok(Number.isInteger(v));
    assert.throws(() => m.computeTotals([{ unitMinor: 1.5, quantity: 1 }])); assert.throws(() => m.computeTotals([]));
  });
  await t('commerce: order state machine blocks invalid transitions', () => {
    let o = { id: 1, status: 'pending' }; o = m.transition(o, 'paid'); o = m.transition(o, 'fulfilled');
    assert.throws(() => m.transition(o, 'pending')); assert.throws(() => m.transition({ status: 'refunded' }, 'paid'));
  });
  await t('commerce: signed webhook verification with replay window', () => {
    const raw = '{"id":"evt_1"}', ts = 1_800_000_000, secret = 'whsec_test';
    const sig = createHmac('sha256', secret).update(`${ts}.${raw}`).digest('hex');
    assert.equal(m.verifySignedWebhook({ rawBody: raw, signature: sig, timestamp: ts, secret, nowSec: ts + 10 }), true);
    assert.equal(m.verifySignedWebhook({ rawBody: raw, signature: sig, timestamp: ts, secret, nowSec: ts + 4000 }), false);
    assert.equal(m.verifySignedWebhook({ rawBody: raw + ' ', signature: sig, timestamp: ts, secret, nowSec: ts + 10 }), false);
  });
  await t('commerce: event processor is idempotent and retries after failure', async () => {
    let paid = 0, failOnce = true;
    const p = m.createEventProcessor({ 'payment.succeeded': async () => { if (failOnce) { failOnce = false; throw new Error('db down'); } paid++; } });
    const ev = { id: 'evt_9', type: 'payment.succeeded' };
    await assert.rejects(() => p(ev));                       // first attempt fails, event not marked
    assert.equal((await p(ev)).status, 'processed');         // retry succeeds
    assert.equal((await p(ev)).status, 'duplicate');         // redelivery ignored
    assert.equal(paid, 1); assert.equal((await p({ id: 'x', type: 'unknown' })).status, 'unhandled');
  });
}
