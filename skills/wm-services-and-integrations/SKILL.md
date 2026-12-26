---
name: wm-services-and-integrations
description: Selects and integrates third-party services for websites safely and cheaply. Covers a build-versus-buy rubric, forms and lead capture (with a tested hardened handler), transactional and marketing email with SPF, DKIM and DMARC, file and media storage, search, analytics with consent, headless CMS, queues and scheduled jobs, observability and uptime monitoring, maps, chat and scheduling widgets, SMS and WhatsApp in India, AI features with cost controls, and governance of third-party scripts for performance, privacy and security. Use when adding any external service, widget, email or notification flow, analytics, CMS, search or AI feature to a site.
---

# Services and integrations

**Paths.** Every path here starts from this skill's own folder (the one holding `SKILL.md`), and `../<skill-name>/` is a neighbouring skill. Run a script by its full path while staying in the user's project folder, so output lands in the project. If a neighbouring skill is not installed, say so instead of guessing another location.

Every integration adds cost, latency, a privacy obligation, a security surface and a failure mode. Add the ones that earn their place, wrap them, and plan for them to break.

## Operating contract

- Probe before promising: check which tools exist (code execution, browser, ffmpeg, network) and say what you could not verify.
- Measure before judging: prefer this skill's scripts and numeric checks to eyeballing; open screenshots only for flagged problems and the final review.
- Never invent facts such as versions, prices, quotas, API shapes, legal rules or quotes. Verify them, cite the source and date, or leave a clearly marked slot.
- Pair every prohibition with its replacement and apply the replacement.
- When the `web-master` skill is available, follow its routing, precedence order and release gate. Otherwise apply this order: safety, accessibility and law; client brand; these rules; reference databases; tool defaults.

## 1. Build or buy rubric

Score each option on a one-line answer:

| Question | Pushes toward buy | Pushes toward build |
|---|---|---|
| Is this core to the product's value? | No | Yes |
| Is the problem security-critical and well solved (auth, payments, email delivery)? | Yes | No |
| Does a vendor meet needs at a tolerable monthly cost at expected scale? | Yes | No |
| Can we exit later (export data, standard formats)? | Yes | n/a |
| Does it need heavy customisation? | No | Yes |
| Does the vendor's data handling meet legal and customer needs? | Yes | No |

Verify prices and limits live (`wm-hosting-infra-and-cost`). Record choices and rejected options in `TECH_STACK.md`.

## 2. Integration rules (apply to every service)

1. **Wrap it:** call the vendor from one module with your own interface, so replacing it touches one file.
2. **Keep secrets on the server;** browser code gets only public keys.
3. **Time out and handle failure:** every external call has a timeout, retry policy for idempotent calls, and a user-visible fallback.
4. **Limit cost and abuse:** rate limits, per-user quotas and spend caps on anything that sends messages or calls paid APIs.
5. **Minimise data sent:** share only what is needed; document it in the privacy policy (`wm-legal-and-launch`).
6. **Verify webhooks:** signatures on the raw body, replay windows, idempotent handlers (`wm-backend-api-design`).
7. **Load third-party scripts deliberately:** after interaction or consent, deferred, with facades for heavy widgets; audit their performance impact and security (`wm-performance-a11y-seo`, `wm-security-hardening`).
8. **Monitor:** log failures, alert on error rates and quota exhaustion.

## 3. Forms and lead capture

Use `assets/form-handler.mjs` (tested): Origin allowlist, size limit, schema validation, CR/LF header-injection rejection, honeypot, minimum fill time, per-IP rate limit and generic errors. Provide `send(data)` that calls your email or CRM service. Front-end: labelled fields, inline errors, loading state, success message, preserved input on failure, a hidden honeypot field and a `_t` timestamp set at render time. Add a bot-detection or CAPTCHA token check when spam appears. Store submissions in a database as well as emailing them, so nothing is lost when email fails. Confirm consent text and purpose next to the form.

## 4. Email

| Need | Approach |
|---|---|
| Receipts, resets, notifications (transactional) | A transactional email API from a reputable provider; separate sending domain or subdomain |
| Newsletters and campaigns (marketing) | A marketing platform with unsubscribe management, consent records and templates |
| Receiving mail | A normal mailbox provider; do not build it |

Deliverability is configuration: publish SPF, DKIM and DMARC for the sending domain (`references/email-deliverability.md`), use a consistent from-address, warm up volume, keep lists clean, honour unsubscribes, and monitor bounces and complaints. Provider requirements for bulk senders change; verify current rules.

## 5. Storage, media and CDN

Use object storage for user uploads and media, with presigned upload URLs, size and type limits, private buckets by default and public delivery through a CDN. Store only keys and metadata in the database. Use an image or video service when you need on-the-fly transforms or streaming; otherwise pre-generate responsive images (`wm-svg-and-image-pipeline`). Plan retention and deletion.

## 6. Search

Start with database search or a static index at build time for small sites; move to a search service when relevance, typo tolerance or scale demand it. Keep the database as the source of truth and re-index from it.

## 7. Analytics and consent

Choose the least invasive tool that answers your questions (privacy-friendly analytics, server-side events, or a full product analytics platform). Respect consent laws: no non-essential cookies or trackers before consent where required, equal-prominence accept and reject, preferences link, and honest descriptions. Do not send personal data to analytics unless necessary and disclosed. Keep a tracking plan (event names, properties, purpose).

## 8. Content management

| Need | Choice |
|---|---|
| Developers edit content | Markdown/MDX in the repository |
| Marketing team edits pages | Headless CMS with typed schemas, preview and webhooks that trigger rebuilds |
| Store catalogue | Commerce platform admin or a CMS integrated with it |

Model content as structured fields, not blobs of HTML; define image requirements and alt-text fields; plan roles and approval workflows.

## 9. Jobs, queues and scheduling

Use a managed queue or the platform's scheduled functions for email sending, webhooks, report generation and cleanup. Make jobs idempotent, retry with backoff, record status, and alert on failures. Avoid doing long work inside web requests.

## 10. Observability and uptime

Error tracking (capture exceptions with context but scrub personal data), structured logs with request IDs, uptime checks on key pages and APIs, status page for customers, performance monitoring (`web-vitals` field data), and alert routing to a person who will act.

## 11. Widgets and embeds

Maps, chat, booking calendars, review widgets and social feeds are heavy and privacy-sensitive. Prefer links or static map images; use facades that load on click; check accessibility, consent requirements and cookies; give iframes titles and reserved space. Remove widgets that do not measurably help.

## 12. Messaging in India (SMS and WhatsApp)

SMS sender and template registration requirements apply under Indian telecom regulation (DLT) and have lead time: verify the current process with the provider. WhatsApp Business messaging requires approved templates and opt-in. Budget per-message costs; throttle to prevent abuse (OTP pumping); prefer email for non-urgent messages.

## 13. AI features

Server-side proxy with authentication, rate limits and spend caps; retrieval and prompt construction on the server; treat user and retrieved content as untrusted (prompt injection); validate model output before use; stream responses; cache where safe; log without personal data; provide fallbacks and human escalation; evaluate quality with a small test set before launch (`wm-hosting-infra-and-cost` for cost, `wm-security-hardening` for risks).

## 14. Third-party script governance

Maintain an inventory (script, owner, purpose, data shared, loading rule, consent category). Load via a tag manager only when governance exists. Re-audit quarterly; remove unused tags. Use Subresource Integrity for static third-party files where possible, and CSP to restrict origins.

## 15. Agent pitfalls

- Adding a widget or SDK "for completeness".
- Calling vendor APIs directly from the browser with secret keys.
- No timeout, retry or fallback; the page breaks when a vendor is down.
- Email sent from an unverified domain; no SPF/DKIM/DMARC.
- Analytics and chat scripts firing before consent.
- Forms that email only, losing submissions when delivery fails.
- Unbounded AI or SMS endpoints without limits.

## Assets and references

- `assets/form-handler.mjs`: tested hardened form endpoint factory.
- `references/integration-decision-guide.md`: per-integration quick guide (options, risks, cost drivers, privacy).
- `references/email-deliverability.md`: DNS records and rollout for SPF, DKIM, DMARC.
