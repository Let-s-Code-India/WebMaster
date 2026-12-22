// Web Master commerce helpers (Node 18+, ES module, no dependencies).
// Integer money maths, tax splitting, an order state machine, signed-webhook verification and idempotent event processing.
// Money is ALWAYS integer minor units (paise, cents). Tax rates and legal treatment come from your accountant or the
// official source: verify before use. These helpers do arithmetic and bookkeeping only.

import { createHmac, timingSafeEqual } from 'node:crypto';

const DECIMALS = { INR: 2, USD: 2, EUR: 2, GBP: 2, AED: 2, SGD: 2, JPY: 0, KRW: 0, KWD: 3, BHD: 3 };
const decimalsOf = (cur) => (cur in DECIMALS ? DECIMALS[cur] : 2);

/** "1499.50" -> 149950 (INR). Rejects floats, extra precision and junk. */
export function toMinor(amount, currency = 'INR') {
  const d = decimalsOf(currency);
  const s = String(amount).trim();
  const m = /^(\d{1,12})(?:\.(\d+))?$/.exec(s);
  if (!m) throw new Error(`invalid amount: ${s}`);
  const frac = m[2] ?? '';
  if (frac.length > d) throw new Error(`too many decimals for ${currency}`);
  return Number(m[1]) * 10 ** d + Number(frac.padEnd(d, '0') || 0);
}

/** For display only. 149950 -> "₹1,499.50" (en-IN grouping). Never compute with the result. */
export function formatMoney(minor, currency = 'INR', locale = 'en-IN') {
  const d = decimalsOf(currency);
  return new Intl.NumberFormat(locale, { style: 'currency', currency, minimumFractionDigits: d, maximumFractionDigits: d }).format(minor / 10 ** d);
}

const roundDiv = (num, den) => Math.floor((2 * num + den) / (2 * den));   // round half up for non-negative integers

/** Split an amount into net, tax and gross using basis points (1800 = 18%). */
export function splitTax(amountMinor, rateBps, mode = 'exclusive') {
  if (!Number.isInteger(amountMinor) || amountMinor < 0) throw new Error('amount must be a non-negative integer');
  if (mode === 'exclusive') { const tax = roundDiv(amountMinor * rateBps, 10000); return { net: amountMinor, tax, gross: amountMinor + tax }; }
  const net = roundDiv(amountMinor * 10000, 10000 + rateBps);   // amount already includes tax
  return { net, tax: amountMinor - net, gross: amountMinor };
}

/** Percentage discount in basis points, rounded half up, capped at the subtotal. */
export const percentOff = (subtotalMinor, bps) => Math.min(subtotalMinor, roundDiv(subtotalMinor * bps, 10000));

/** Totals computed ON THE SERVER from trusted prices. items: [{ unitMinor, quantity }]. */
export function computeTotals(items, { shippingMinor = 0, discountMinor = 0, taxRateBps = 0, taxMode = 'exclusive' } = {}) {
  if (!items.length) throw new Error('empty cart');
  let subtotal = 0;
  for (const { unitMinor, quantity } of items) {
    if (!Number.isInteger(unitMinor) || unitMinor < 0 || !Number.isInteger(quantity) || quantity < 1 || quantity > 1000) throw new Error('invalid line');
    subtotal += unitMinor * quantity;
  }
  const discount = Math.min(discountMinor, subtotal);
  const taxable = subtotal - discount + (taxMode === 'exclusive' ? shippingMinor : 0);
  const t = splitTax(taxMode === 'exclusive' ? taxable : subtotal - discount + shippingMinor, taxRateBps, taxMode);
  const total = taxMode === 'exclusive' ? subtotal - discount + shippingMinor + t.tax : subtotal - discount + shippingMinor;
  return { subtotal, discount, shipping: shippingMinor, tax: t.tax, total };
}

const FLOW = { pending: ['paid', 'failed', 'cancelled'], failed: ['pending', 'cancelled'], paid: ['fulfilled', 'refunded', 'cancelled'], fulfilled: ['refunded'], cancelled: [], refunded: [] };
/** Order status transitions; throws on an invalid move so bugs surface instead of corrupting state. */
export function transition(order, to) {
  if (!(FLOW[order.status] || []).includes(to)) throw new Error(`invalid transition ${order.status} -> ${to}`);
  return { ...order, status: to };
}

/** Provider-style signature: HMAC-SHA256 over `${timestamp}.${rawBody}`, hex, with a replay window. */
export function verifySignedWebhook({ rawBody, signature, timestamp, secret, toleranceSec = 300, nowSec = Math.floor(Date.now() / 1000) }) {
  if (!Number.isFinite(+timestamp) || Math.abs(nowSec - +timestamp) > toleranceSec) return false;
  const want = Buffer.from(createHmac('sha256', secret).update(`${timestamp}.${rawBody}`).digest('hex'));
  const got = Buffer.from(String(signature || ''));
  return want.length === got.length && timingSafeEqual(want, got);
}

/** Process each provider event at most once. `store` needs has(id) and add(id) (use a unique database key in production). */
export function createEventProcessor(handlers, store = (() => { const s = new Set(); return { has: (i) => s.has(i), add: (i) => s.add(i) }; })()) {
  return async (event) => {
    if (!event || !event.id || !event.type) return { status: 'ignored' };
    if (await store.has(event.id)) return { status: 'duplicate' };
    const h = handlers[event.type];
    if (!h) { await store.add(event.id); return { status: 'unhandled' }; }
    await h(event);
    await store.add(event.id);      // mark after success so a crash leads to a retry
    return { status: 'processed' };
  };
}
