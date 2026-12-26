# Integration decision guide

## Contents
1. Quick guide table
2. Evaluation checklist for any vendor
3. Fallback patterns
4. Exit planning

## 1. Quick guide

| Integration | Options (verify current offerings) | Main risks | Cost drivers | Privacy notes |
|---|---|---|---|---|
| Forms | Own endpoint (`form-handler.mjs`), form-backend services | Spam, lost submissions, header injection | Submissions, add-ons | Consent text, retention |
| Transactional email | Dedicated email APIs, cloud email services | Deliverability, domain reputation, bounces | Emails per month, dedicated IPs | Content may contain personal data |
| Marketing email | Newsletter platforms | Consent, unsubscribes, list quality | Contacts, sends | Consent records, regional laws |
| SMS / WhatsApp | Messaging providers | Registration lead time (DLT in India), OTP abuse, delivery | Per message | Phone numbers are personal data |
| Object storage / CDN | Object storage with CDN, image/video services | Public buckets, egress charges | Storage, requests, egress | Retention and deletion |
| Search | Database search, static index, hosted search | Index drift, per-request pricing | Records, searches | Query logs |
| Analytics | Privacy-friendly analytics, product analytics, server-side events | Consent, data sent to vendors, ad blockers | Events | Cookies, identifiers |
| CMS | Markdown, headless CMS | Lock-in, preview complexity | Seats, API calls | Editor accounts |
| Auth | Managed identity or library | Lock-in, MFA/SMS costs | Monthly active users | Identity data location |
| Payments | See `wm-payments-and-commerce` | Fraud, compliance | Percentage plus fixed fees | Payment data stays with the provider |
| Error tracking | Error-tracking services | PII in events | Events, retention | Scrub personal data |
| Uptime monitoring | Hosted monitors | Alert fatigue | Checks, locations | None |
| Maps | Static maps, tile providers, embedded maps | Heavy scripts, API keys, consent | Map loads | Location data |
| Chat/support | Chat widgets, help desks | Heavy scripts, consent, spam | Seats, conversations | Conversation storage |
| Scheduling | Booking tools, own calendar integration | Double bookings, time zones | Seats, bookings | Personal data |
| AI/LLM | Hosted model APIs | Cost abuse, prompt injection, data sharing | Tokens | Provider data use terms |
| Feature flags / A/B | Flag services, config files | Complexity, flicker | Events, seats | Experiment data |

## 2. Evaluation checklist for any vendor

1. Does it solve a documented requirement in the PRD?
2. What does it cost at low, expected and high usage (verified live)?
3. What data leaves our system and where is it stored? Is there a data processing agreement, regional hosting, a deletion path?
4. How does it fail (timeouts, rate limits, outages) and what is our fallback?
5. Performance impact on pages (scripts, requests, blocking)?
6. Security: authentication method, webhook signing, key rotation, audit logs.
7. Accessibility of any UI it injects.
8. Support quality, uptime history, roadmap stability.
9. Exit path: export formats, API access, contract terms.

## 3. Fallback patterns

| Failure | Fallback |
|---|---|
| Email provider down | Queue and retry; store the message; alert |
| Search service down | Database search or static results |
| Analytics blocked or down | Ignore silently; never block rendering |
| Maps or chat widget fails to load | Static address and contact link |
| Payment provider timeout | Order stays pending; retry with idempotency key |
| AI model slow or unavailable | Cached or rule-based answer; human contact option |
| CMS down | Serve the last static build |

## 4. Exit planning

Keep exports and backups of vendor-held data, wrap each vendor behind your own module, avoid vendor-specific data shapes in your core model, record API keys and webhook endpoints in the README, and review contracts for notice periods and data return.
