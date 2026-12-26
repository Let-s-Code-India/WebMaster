---
name: wm-payments-and-commerce
description: Builds safe online checkout and commerce. Decides hosted commerce versus custom, picks a payment provider for the market (UPI, cards, netbanking and wallets in India, or international), designs server-side pricing, orders and state machines, signed idempotent webhooks, inventory without overselling, refunds, subscriptions, taxes and invoices at a high level, India specifics such as UPI, COD and GST, PCI scope, testing and go-live, with tested integer-money, tax, webhook and state helpers. Use when adding a store, cart, checkout, payments, subscriptions, donations or invoices, or reviewing an existing payment flow.
---

# Payments and commerce

**Paths.** Every path here starts from this skill's own folder (the one holding `SKILL.md`), and `../<skill-name>/` is a neighbouring skill. Run a script by its full path while staying in the user's project folder, so output lands in the project. If a neighbouring skill is not installed, say so instead of guessing another location.

Money code must be boring, exact and idempotent. The browser is never trusted with prices, and a success redirect is never proof of payment.

## Operating contract

- Probe before promising: check which tools exist (code execution, browser, ffmpeg, network) and say what you could not verify.
- Measure before judging: prefer this skill's scripts and numeric checks to eyeballing; open screenshots only for flagged problems and the final review.
- Never invent facts such as versions, prices, quotas, API shapes, legal rules or quotes. Verify them, cite the source and date, or leave a clearly marked slot.
- Pair every prohibition with its replacement and apply the replacement.
- When the `web-master` skill is available, follow its routing, precedence order and release gate. Otherwise apply this order: safety, accessibility and law; client brand; these rules; reference databases; tool defaults.

## 1. Build or buy

| Situation | Choice |
|---|---|
| Standard catalogue, few products, small team | Hosted commerce platform (Shopify and similar) or a payment-link/checkout product |
| Content site with a few paid items, donations, bookings | Provider-hosted checkout or payment links |
| Custom product logic (configurators, marketplaces, subscriptions with usage) | Custom backend on top of a payment provider, possibly with a headless commerce engine |
| Digital goods, courses | Provider checkout plus entitlement logic |

Custom commerce adds tax, invoicing, inventory, refunds, fraud, support and compliance work. Choose it only when the product needs it.

## 2. Choose the provider (verify availability, fees and onboarding live)

| Market | Common options | Notes |
|---|---|---|
| India (INR) | Razorpay, Cashfree, PayU and similar gateways | UPI, cards, netbanking, wallets, EMI; settlement timelines, KYC, fee structure, GST on fees, UPI rules: verify current terms |
| International | Stripe, PayPal, Adyen and similar | Check availability and onboarding for your business country |
| Subscriptions | Provider billing products | Dunning, proration and tax handling vary |

Compare: supported payment methods for the audience, fees by method, settlement time, refund and dispute handling, test tooling, webhooks quality, documentation, support, exit options. Use `wm-hosting-infra-and-cost` for the live-verification routine.

## 3. Security and PCI scope

- Never handle raw card data. Use provider-hosted pages or provider-hosted fields so card numbers never touch your servers. Never store card numbers or CVV, nor log them.
- API secret keys live only on the server; browser code gets publishable keys only.
- All amounts, currencies, discounts, taxes and shipping are computed on the server from trusted catalogue data (`computeTotals`); ignore any price sent from the client.
- Use HTTPS, strict CSP and rate limits; protect against card testing (CAPTCHA or bot checks on checkout and payment-method endpoints, velocity limits).

## 4. The order flow

```
1 Client: POST /checkout {cart, address, idempotency key}
2 Server: validate cart; load trusted prices; check stock; compute totals; create order (pending) in a transaction; reserve stock
3 Server: create provider order/session with amount, currency, order ID in metadata; return the provider handle
4 Client: provider-hosted payment (redirect or embedded fields)
5 Provider -> Server: signed webhook (payment succeeded/failed)
6 Server: verify signature on raw body; dedupe by event ID; load order; check amount and currency match; transition pending -> paid; commit; trigger fulfilment and email
7 Client: success page polls order status (never trusts the redirect parameters)
```

Rules:
- **The webhook (or a server-side fetch from the provider) is the source of truth.** The return URL only shows status.
- **Idempotency everywhere:** idempotency keys on create calls, event ID deduplication in webhooks (`createEventProcessor`), unique constraints in the database.
- **State machine:** `pending -> paid -> fulfilled`, with `failed`, `cancelled`, `refunded`; invalid transitions throw (`transition`).
- **Reconciliation:** a scheduled job compares provider records with orders and fixes missed webhooks.
- Respond to webhooks with 2xx quickly; do heavy work asynchronously; handle out-of-order and duplicate delivery.
- Verify amount and currency against the order before marking paid.

## 5. Money and tax

- Integer minor units only (`toMinor`, `formatMoney` for display). No floats. Round once, with a documented rule, and keep line totals consistent with the invoice total.
- Taxes: store tax-inclusive or exclusive pricing deliberately; compute tax by basis points (`splitTax`); keep the rate and the rule on the order. For India, GST rates, invoice contents (GSTIN, HSN/SAC codes, place of supply), e-invoicing thresholds and the treatment of shipping and discounts must come from your accountant or the official source: this pack does not hard-code rates or legal rules.
- Currency: one currency per order; if offering several, store the exchange basis and rounding.
- Refunds create their own records linked to the order and to provider refund IDs.

## 6. Inventory and carts

- Carts: persisted server-side for signed-in users (and via a signed cookie or local storage for guests); validate on every change.
- Stock: reserve atomically (`UPDATE ... SET stock = stock - $qty WHERE stock >= $qty`) when checkout starts, release on expiry, failure or cancellation; avoid read-then-write races (`wm-database-and-data-modeling`).
- Limits per order and per customer; protection against scalpers and bots on hot drops.
- Digital goods: entitlements granted only from verified payment events.

## 7. India specifics

- Payment methods: UPI (intent and collect flows), cards, netbanking, wallets, EMI; offer UPI prominently on mobile.
- Cash on delivery: higher cancellation and returns risk; use confirmation (OTP or call), order value caps and optional prepaid incentives; remittance tracking.
- Addresses: six-digit PIN code, state, landmark; serviceability check by PIN; phone number with +91.
- Invoices and GST: use accounting software or a provider that supports compliant invoices; keep refund and cancellation policies consistent with consumer rules (`wm-legal-and-launch`).
- Language and trust: show prices in INR with en-IN grouping, delivery estimates, return policy and support contact near the pay button.

## 8. Subscriptions and donations

Use provider billing objects, handle failed payments (retries and dunning emails), prorations, trials, cancellation and grace periods, and keep access control in sync with webhook events. For donations: clear amounts, recurring opt-in, receipts, and any tax-benefit documentation handled with the organisation's advisers.

## 9. Testing and go-live

- Use the provider's sandbox and test instruments for success, decline, authentication-required, timeout and refund paths; replay duplicate and out-of-order webhooks; test an amount mismatch and a forged signature.
- Test inventory races (two buyers, one item) and double submissions.
- Go-live checklist: live keys only on the server, webhook endpoint registered and verified, signature secret stored, tax and invoice settings verified, policies published (refund, shipping, privacy, terms), emails tested, monitoring and alerts on payment failures, a manual live test with a small real payment and refund.

## 10. Agent pitfalls

- Trusting prices, totals or user IDs sent by the client.
- Marking orders paid from the redirect URL.
- Parsing the webhook body before verifying the raw bytes; not deduplicating events.
- Using floating-point money; inconsistent rounding.
- Storing or logging card data; putting secret keys in client code.
- Overselling because stock is checked and decremented in separate steps.
- Hard-coding tax rates and legal rules from memory.
- No reconciliation, no refund path, no policy pages.

## Assets and references

- `assets/commerce-helpers.mjs`: tested `toMinor`, `formatMoney`, `splitTax`, `percentOff`, `computeTotals`, `transition`, `verifySignedWebhook`, `createEventProcessor`.
- `references/commerce-flows.md`: checkout sequence, webhook handler sketch, provider signature notes, refund flow, order tables, pre-launch checklist.
