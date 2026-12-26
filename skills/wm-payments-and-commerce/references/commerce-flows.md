# Commerce flows

## Contents
1. Webhook handler sketch
2. Provider signature notes
3. Order tables
4. Refund flow
5. Failure scenarios to test
6. Pre-launch checklist

## 1. Webhook handler sketch

```js
import { verifySignedWebhook, createEventProcessor, transition } from './commerce-helpers.mjs';

const process = createEventProcessor({
  'payment.succeeded': async (event) => {
    const { orderId, amountMinor, currency } = event.data;
    await db.tx(async (tx) => {
      const order = await tx.orders.lockById(orderId);              // SELECT ... FOR UPDATE
      if (!order) throw new Error('unknown order');
      if (order.totalMinor !== amountMinor || order.currency !== currency) throw new Error('amount mismatch');
      if (order.status === 'paid' || order.status === 'fulfilled') return;   // already handled
      await tx.orders.update(orderId, transition(order, 'paid'));
      await tx.outbox.add({ type: 'order.paid', orderId });          // email and fulfilment run from the outbox
    });
  },
}, dbEventStore);                                                    // unique constraint on provider event id

export async function POST(req) {
  const raw = await req.text();                                      // raw bytes, before JSON.parse
  const ok = verifySignedWebhook({ rawBody: raw, signature: req.headers.get('x-signature'), timestamp: req.headers.get('x-timestamp'), secret: process.env.WEBHOOK_SECRET });
  if (!ok) return new Response('invalid signature', { status: 400 });
  const result = await process(JSON.parse(raw));
  return new Response(JSON.stringify(result), { status: 200 });
}
```

Use the verification method your provider documents (their SDK or documented HMAC scheme). The helper shows the common pattern: HMAC over timestamp and raw body, timing-safe compare, replay window.

## 2. Provider signature notes (confirm in current documentation)

- Some providers sign `timestamp.rawBody` and send both in one header; others sign the raw body only; some return a signature at checkout completion that you verify with the order and payment IDs joined by a separator and your secret. Follow the provider's exact formula.
- Always use constant-time comparison and always use the raw request body.
- Rotate webhook secrets periodically and when staff with access leave.

## 3. Order tables (see `wm-database-and-data-modeling` for the schema starter)

| Table | Key columns |
|---|---|
| `orders` | id, user_id, status, total_minor, currency, payment_ref, idempotency_key, created_at |
| `order_items` | order_id, product_id, quantity, unit_price_minor (snapshot) |
| `payments` | id, order_id, provider, provider_payment_id, amount_minor, status, raw_event_id |
| `refunds` | id, payment_id, amount_minor, reason, provider_refund_id, status |
| `webhook_events` | provider_event_id (unique), type, received_at, processed_at, payload_hash |
| `inventory_reservations` | id, product_id, quantity, order_id, expires_at |
| `outbox` | id, type, payload, created_at, processed_at |

## 4. Refund flow

1. Authorise: only staff with permission; record the reason and the amount (full or partial; not above the paid amount).
2. Create the refund through the provider API with an idempotency key.
3. Mark the refund pending; update on the provider webhook; transition the order to refunded when the full amount is returned.
4. Restock if appropriate; notify the customer; record the accounting adjustment.

## 5. Failure scenarios to test

| Scenario | Expected behaviour |
|---|---|
| Payment succeeds but the browser closes before redirect | Webhook marks the order paid; the customer sees it on return |
| Webhook delivered twice or out of order | No double fulfilment; final state correct |
| Forged webhook | Rejected with 400, logged |
| Amount differs from the order | Not marked paid; alert |
| Two buyers, last item | Exactly one succeeds |
| Provider outage during order creation | Order stays pending; retry with the same idempotency key; no duplicate charge |
| Customer retries after failure | A new payment attempt for the same order, not a duplicate order |
| Expired reservation | Stock released; payment attempt rejected or order cancelled |

## 6. Pre-launch checklist

- [ ] Server computes every amount from trusted data.
- [ ] Secret keys only on the server; webhook secret stored securely.
- [ ] Webhook endpoint verified, idempotent, quick to respond.
- [ ] Reconciliation job and alerting on failures and mismatches.
- [ ] Policies live: refund, cancellation, shipping, privacy, terms; seller and grievance details where required.
- [ ] Receipts and invoices correct for your jurisdiction (reviewed by an accountant).
- [ ] Test and live modes configured separately; no test keys in production.
- [ ] Real small payment and refund performed end to end.
- [ ] Support process for failed payments and disputes.
