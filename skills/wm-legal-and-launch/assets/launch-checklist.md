# Launch checklist

> Paths in this file start from the skill folder (the one holding `SKILL.md`), not from this file's folder.

Copy into the project, tick items with evidence (command output, screenshot, link), and attach to the release report. Items marked (auto) are covered by `scripts/ship_check.py`; the rest need a human or another tool.

## Contents
1. Domain, DNS and certificates
2. Content and legal
3. Quality gates
4. Security
5. Data, email and payments
6. Analytics, consent and monitoring
7. Backup, rollback and handover
8. Launch day
9. First week

## 1. Domain, DNS and certificates

- [ ] Domain registered in the owner's name with auto-renew and two-factor on the registrar account.
- [ ] DNS records documented (A/AAAA/CNAME, MX, SPF, DKIM, DMARC); low TTL during cutover, restored after.
- [ ] HTTPS valid for apex and `www`; redirects to one canonical host; HSTS after confirming HTTPS everywhere.
- [ ] Redirects from old URLs (301) tested; no redirect chains.

## 2. Content and legal

- [ ] No placeholder content, lorem ipsum, TODOs, fake testimonials, logos or metrics (auto: placeholder scan).
- [ ] Privacy Policy, Terms of Service, Cookie Policy and, for stores, Refund and Shipping policy are live, linked in the footer, with every `[[PLACEHOLDER]]` filled (auto: privacy/terms presence, open placeholders) and reviewed by a lawyer.
- [ ] Business identity shown where required (legal name, address, contact, grievance officer, tax IDs).
- [ ] Cookie banner and preferences work; non-essential scripts blocked until consent where required.
- [ ] Image, font and media licences recorded; third-party content permissions in writing.
- [ ] Accessibility statement and contact for accessibility feedback where appropriate.

## 3. Quality gates

- [ ] `../wm-testing-and-visual-qa/scripts/viewport_shots.py` shows no overflow at 375, 768, 1280, 1920; contact sheet reviewed.
- [ ] `../wm-performance-a11y-seo/scripts/page_audit.py` has no FAIL on key pages; Lighthouse or equivalent meets the budget.
- [ ] Core Web Vitals targets met in lab; field data monitored after launch.
- [ ] Keyboard-only pass, screen-reader spot check, reduced-motion pass, 200 percent zoom.
- [ ] Videos: `../wm-video-on-the-web/scripts/video_audit.py` and `../wm-video-on-the-web/scripts/play_check.py` pass; posters present; pause control exists.
- [ ] `../wm-design-direction/scripts/slop_scan.py` has no HIGH findings; `../wm-animation-foundations/scripts/motion_lint.py` clean; `../wm-animation-debugging/scripts/frame_probe.py` within thresholds.
- [ ] 404 and 500 pages designed; forms tested with valid, invalid and empty input (auto: 404 presence).
- [ ] Cross-browser: Chromium, WebKit, Firefox; one real iPhone and one Android phone if possible.
- [ ] `robots.txt`, `sitemap.xml`, canonical, Open Graph and favicon present (auto).

## 4. Security

- [ ] `../wm-security-hardening/scripts/secret_scan.py` clean, including history; no `.env` committed (auto).
- [ ] `../wm-security-hardening/scripts/headers_check.py` on the production URL: CSP, HSTS, nosniff, framing, referrer, permissions, cookie flags.
- [ ] `../wm-frontend-architecture/scripts/verify_deps.py` and dependency audit reviewed; lockfile committed.
- [ ] Authorisation tests pass (another user's data not reachable); rate limits on auth, forms, email, SMS, AI.
- [ ] Admin areas protected with MFA; default credentials removed; debug routes off.
- [ ] Security audit report with independent verification; no open critical or high findings.

## 5. Data, email and payments

- [ ] Database backups on, restore tested; migrations applied; least-privilege database roles.
- [ ] Row-level security or equivalent verified on every exposed table.
- [ ] Email: SPF, DKIM, DMARC pass; test messages reach inboxes; unsubscribe works for marketing mail.
- [ ] Payments: live keys on the server only, webhooks verified, test purchase and refund completed, tax and invoice settings checked.
- [ ] Personal-data inventory, retention periods and deletion/export process documented.

## 6. Analytics, consent and monitoring

- [ ] Analytics configured with consent rules; events verified; no personal data in event properties.
- [ ] Error tracking, uptime checks and alert routing set, with a named person on call for launch week.
- [ ] Search console and webmaster tools verified; sitemap submitted.

## 7. Backup, rollback and handover

- [ ] Rollback command documented and tried on staging.
- [ ] README: run, build, deploy, environment variables, scripts; `.env.example` complete.
- [ ] Credentials and domain handed to the owner through a password manager or secure channel; third-party accounts in the owner's name.
- [ ] Asset sources, licences and any open `[[REAL: ...]]` slots listed in the hand-off.
- [ ] `RELEASE_REPORT.md` verdict is not BLOCKED; remaining manual items listed with owners.

## 8. Launch day

- [ ] Freeze content and code; tag the release.
- [ ] Deploy; run the smoke test (home, primary flow, form, checkout sandbox or live small payment).
- [ ] Verify DNS, HTTPS, redirects, headers and email on the real domain.
- [ ] Remove staging noindex or password protection only on the production site.
- [ ] Announce only after verification.

## 9. First week

- [ ] Watch errors, uptime, Core Web Vitals, form submissions and payment success daily.
- [ ] Check search console for crawl errors; fix broken links and 404s from logs.
- [ ] Review analytics for drop-offs on the primary flow; schedule fixes.
- [ ] Rotate any credentials shared during development.
- [ ] Hold a short retrospective; update the playbook.
