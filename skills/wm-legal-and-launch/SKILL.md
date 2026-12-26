---
name: wm-legal-and-launch
description: Takes a website from built to safely launched. Produces legal pages from placeholder templates (privacy policy, terms of service, cookie policy, refund and shipping policy) with a fill tool, explains consent and compliance areas to verify with counsel, runs an automated release gate that scans a project and writes RELEASE_REPORT.md with a BLOCKED, READY WITH WARNINGS or READY verdict, supplies a full launch checklist, handover and post-launch routines. Use before any public launch, when a site needs privacy or terms pages, cookie consent, store policies, a final quality and security review, or when someone asks whether the site is ready to go live.
---

# Legal pages and launch

**Paths.** Every path here starts from this skill's own folder (the one holding `SKILL.md`), and `../<skill-name>/` is a neighbouring skill. Run a script by its full path while staying in the user's project folder, so output lands in the project. If a neighbouring skill is not installed, say so instead of guessing another location.

Launching is a procedure, not a feeling. This skill supplies the pages every site needs, a repeatable gate that blocks unsafe releases, and an honest report of what was and was not verified.

## Operating contract

- Probe before promising: check which tools exist (code execution, browser, ffmpeg, network) and say what you could not verify.
- Measure before judging: prefer this skill's scripts and numeric checks to eyeballing; open screenshots only for flagged problems and the final review.
- Never invent facts such as versions, prices, quotas, API shapes, legal rules or quotes. Verify them, cite the source and date, or leave a clearly marked slot.
- Pair every prohibition with its replacement and apply the replacement.
- When the `web-master` skill is available, follow its routing, precedence order and release gate. Otherwise apply this order: safety, accessibility and law; client brand; these rules; reference databases; tool defaults.

## 1. The release gate

```
python3 scripts/ship_check.py <project> --out RELEASE_REPORT.md
```

The script inspects the repository and writes a report with a verdict:

| Verdict | Meaning |
|---|---|
| BLOCKED | At least one FAIL (committed `.env`, secrets in source, secret-looking variables exposed to the browser, missing `.gitignore` rules, no privacy policy) |
| READY WITH WARNINGS | No FAIL, but WARNs remain (missing terms, open `[[PLACEHOLDER]]` slots, placeholder content, missing robots or sitemap, no 404 page, no CI, no lockfile, no security headers configured, debug statements, XSS-prone APIs, large files) |
| READY | Everything the script can check passes |

The report ends with a manual-verification list that automation cannot prove (visual quality on real devices, keyboard and screen-reader pass, performance on slow networks, legal review, payments with live keys, email deliverability, backup restore). Never tell the owner a site is "ready" without showing this report, the outputs of the other QA scripts, and the unverified items. A BLOCKED verdict stops the launch unless the owner knowingly accepts the risk in writing.

## 2. Required pages

| Page | When | Template |
|---|---|---|
| Privacy Policy | Always when any personal data is collected (forms, accounts, analytics, cookies) | `assets/privacy-policy.template.md` |
| Terms of Service | Accounts, payments, user content, any service with obligations | `assets/terms-of-service.template.md` |
| Cookie Policy and consent | Any non-essential cookies or trackers | `assets/cookie-policy.template.md` |
| Refund, Cancellation and Shipping Policy | Stores and paid services | `assets/refund-shipping-policy.template.md` |
| Accessibility statement | Public-sector, large or regulated sites; good practice elsewhere | short statement with contact |
| Business details and grievance contact | Where sellers must display them (for example e-commerce rules in India) | footer or contact page |

Procedure:
1. List placeholders: `python3 scripts/legal_fill.py --list assets/*.template.md`.
2. Collect the real values from the owner (legal entity, address, contacts, processors, retention periods, jurisdictions). Never invent them.
3. Fill: `python3 scripts/legal_fill.py --fill assets/privacy-policy.template.md --values values.json --out privacy-policy.md --strict` (exit code 1 while any placeholder remains).
4. Align the text with what the site actually does: audit cookies, scripts, processors and data flows; remove clauses that do not apply and add the ones that do.
5. Publish at stable URLs, link them in the footer and at consent points (sign-up, checkout, forms), and keep dated versions.
6. Have a qualified lawyer review before launch. The templates are starting structures, not legal advice.

## 3. Compliance map (verify what applies, then act)

This pack does not assert current legal requirements. Identify the regimes that apply to the business and audience, check their current text with counsel, and record decisions.

| Area | Questions to resolve |
|---|---|
| Privacy and data protection | Which laws apply to users and operations (for example India's Digital Personal Data Protection Act, 2023 and its rules, the GDPR and UK GDPR, state privacy laws in the US)? Lawful basis or consent model, notices, rights handling, retention, processors, cross-border transfers, breach notification, children's data |
| Cookies and tracking | Consent requirements for analytics and advertising cookies, how to record consent, equal-prominence reject option, withdrawing consent |
| E-commerce and consumer protection | Seller identity display, pricing and tax display, return and refund rules, grievance officer, marketplace obligations, distance-selling rules |
| Payments | Provider terms, card-data scope, local payment regulations, invoicing and tax registration |
| Accessibility | Applicable standards and deadlines (for example WCAG 2.2 AA, the European Accessibility Act, local rules) |
| Marketing messages | Consent and sender rules for email, SMS and WhatsApp (including registration requirements in India) |
| Content and IP | Licences for fonts, images, video, code and generated assets; user-generated content policies and takedown process |
| Sector rules | Health, finance, education and children's services have extra rules |

## 4. Cookie consent design

- Block non-essential scripts and cookies until the user opts in where consent is required (do not merely hide a banner).
- Equal-prominence Accept and Reject actions; a preferences panel by category; no pre-ticked boxes; no dark patterns; consent as easy to withdraw as to give.
- Record consent (timestamp, version, choices) where required; honour it across sessions.
- Keep strictly necessary storage minimal and documented.
- Test: load the site with consent denied and verify with the network panel that no analytics or marketing requests fire.

## 5. Launch checklist

`assets/launch-checklist.md` covers domain and DNS, content and legal, quality gates, security, data, email and payments, analytics and monitoring, backup and rollback, handover, launch day and the first week. Items marked (auto) are covered by `ship_check.py`; attach evidence for the rest.

## 6. Handover package

Deliver the code and build, `README.md`, `.env.example`, the release report, the security report, the asset sources and licences list, open slots and decisions list (`ASSUMPTIONS.md`), credentials transfer instructions via a secure channel, the rollback and restore steps, and a short maintenance guide (dependency updates, key rotation, backups, who to call).

## 7. After launch

Watch errors, uptime, Core Web Vitals, forms and payments daily for a week; fix issues quickly; rotate temporary credentials; review search console and analytics; schedule dependency and key-rotation reviews; update legal pages when the site's data practices change.

## 8. Agent pitfalls

- Writing legal text from memory and presenting it as authoritative.
- Filling placeholders with invented company details.
- Publishing a banner without actually blocking scripts.
- Declaring launch readiness from a green build alone.
- Forgetting the 404 page, robots, sitemap, social card and favicon.
- Leaving staging protection or `noindex` on production, or removing it from staging.
- Not testing the live payment, email and webhook paths.

## Scripts and assets

- `scripts/ship_check.py`: automated release gate producing `RELEASE_REPORT.md`.
- `scripts/legal_fill.py`: list and fill `[[PLACEHOLDER]]` slots with a strict mode.
- `assets/privacy-policy.template.md`, `assets/terms-of-service.template.md`, `assets/cookie-policy.template.md`, `assets/refund-shipping-policy.template.md`.
- `assets/launch-checklist.md`.
