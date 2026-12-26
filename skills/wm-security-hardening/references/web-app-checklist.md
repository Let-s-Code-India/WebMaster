# Web app security checklist

> Paths in this file start from the skill folder (the one holding `SKILL.md`), not from this file's folder.

Use as a review map (aligned with common OWASP-style categories; consult the current OWASP Top 10 edition for updates).

## Contents
1. Access control
2. Authentication and session management
3. Injection and input handling
4. Cross-site scripting and output encoding
5. Cross-site request forgery and clickjacking
6. Server-side request forgery
7. Cryptography and data protection
8. Security misconfiguration
9. Vulnerable and outdated components, supply chain
10. File uploads
11. Logging, monitoring, incident readiness
12. Business logic and abuse
13. AI features
14. Quick test script

## 1. Access control

- [ ] Every route and API endpoint requires authentication unless explicitly public.
- [ ] Object-level checks everywhere: queries include the owner or tenant.
- [ ] Function-level checks: admin and staff actions enforced on the server.
- [ ] No role, price or user ID accepted from the client.
- [ ] Row-level security enabled and tested on every exposed table.
- [ ] Direct object references are not guessable or are protected regardless.
- [ ] CORS allowlist; no wildcard with credentials.

## 2. Authentication and session management

- [ ] Strong password hashing; rate limits and lockout; uniform error messages.
- [ ] Reset and verification tokens random, hashed, single-use, short-lived.
- [ ] Sessions rotate on login, expire (idle and absolute), revoke on password change.
- [ ] MFA for admin and staff; recovery codes hashed.
- [ ] Cookies have Secure, HttpOnly, SameSite; no tokens in `localStorage`.
- [ ] OAuth with PKCE, state and nonce; account linking by verified email only.

## 3. Injection and input handling

- [ ] Parameterised queries everywhere; no dynamic SQL from user input.
- [ ] Schema validation on every input; size and depth limits.
- [ ] No shell, template or expression evaluation with user data; no `eval`.
- [ ] Path inputs normalised and confined; no user-controlled file paths.
- [ ] NoSQL operators filtered; JSON parsing limits.

## 4. Cross-site scripting and output encoding

- [ ] Framework escaping not bypassed; no raw HTML insertion of user content.
- [ ] Rich text sanitised with a maintained library and a strict allowlist.
- [ ] CSP with nonces; no `unsafe-inline` or `unsafe-eval` for scripts.
- [ ] URLs from users validated (`javascript:` blocked) before use in `href` and `src`.
- [ ] Markdown rendering configured to disallow raw HTML or sanitised.

## 5. Cross-site request forgery and clickjacking

- [ ] CSRF tokens or equivalent for cookie-authenticated writes; Origin checks.
- [ ] State changes never via GET.
- [ ] `frame-ancestors` (and `X-Frame-Options`) set.

## 6. Server-side request forgery

- [ ] Outbound fetches of user-supplied URLs validated, DNS resolved, private and metadata addresses blocked, redirects limited, timeouts and size caps set.
- [ ] Webhook and image-proxy features reviewed for SSRF.

## 7. Cryptography and data protection

- [ ] TLS everywhere; secrets and tokens generated with a cryptographically secure source.
- [ ] No homemade crypto; modern algorithms and libraries.
- [ ] Sensitive data minimised; encrypted at rest where appropriate; backups protected.
- [ ] Personal data kept out of logs, URLs and analytics.

## 8. Security misconfiguration

- [ ] Debug modes, stack traces, directory listings, sample routes disabled in production.
- [ ] Default credentials removed; admin panels not publicly guessable.
- [ ] Security headers set (`headers_check.py`).
- [ ] Cloud storage private by default; database not publicly reachable; least-privilege roles.
- [ ] Separate staging and production secrets.

## 9. Vulnerable and outdated components, supply chain

- [ ] `../wm-frontend-architecture/scripts/verify_deps.py` and `npm audit` (or equivalent) run; critical issues fixed.
- [ ] Lockfile committed; install scripts reviewed; new packages vetted.
- [ ] CI uses least-privilege tokens; actions pinned by commit SHA; secrets scoped to environments.
- [ ] Dependency update automation with review.

## 10. File uploads

- [ ] Allowlisted types, verified by content; size limits; random names.
- [ ] Stored outside the web root or in private storage; served with safe headers.
- [ ] Image processing in a sandboxed library; scanning if from untrusted users.

## 11. Logging, monitoring, incident readiness

- [ ] Auth events, permission failures, payment failures and admin actions logged.
- [ ] Alerts for anomalies; log access restricted.
- [ ] Backups tested; incident contacts and rotation runbook documented.

## 12. Business logic and abuse

- [ ] Rate limits on expensive and abusable actions (signup, reset, OTP, email, search, AI).
- [ ] Idempotency on payments and orders; race conditions considered (double spend, stock).
- [ ] Coupons, referrals and trials limited and monitored.
- [ ] Bot protection on forms and checkout.

## 13. AI features

- [ ] Model API keys server-side only; per-user and global spend caps.
- [ ] Prompt injection considered: untrusted text cannot trigger privileged actions; tools constrained; outputs validated and never executed as code or queries.
- [ ] No sensitive data sent to the model unnecessarily; vendor data-use terms reviewed.

## 14. Quick test script (15 minutes, on staging)

1. Create two accounts; try to read and modify each other's data through every endpoint you can find.
2. Call API endpoints without a session and with a tampered session.
3. Change prices, quantities, roles and IDs in requests.
4. Try script tags and HTML in every text field; check output pages.
5. Open the app with browser developer tools: search the JavaScript bundle and network calls for keys and internal URLs.
6. Run `secret_scan.py`, `headers_check.py`, `../wm-frontend-architecture/scripts/verify_deps.py`.
7. Try anonymous access to storage URLs and admin paths.
