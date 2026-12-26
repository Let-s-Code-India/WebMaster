---
name: wm-security-hardening
description: Hardens websites and web apps against common attacks and runs structured security audits. Covers a baseline (HTTPS, security headers and CSP, cookies, CORS, input and output handling, injection, XSS, CSRF, SSRF, uploads, secrets, dependencies and supply chain, rate limiting, logging), the typical weaknesses of AI-generated and vibe-coded apps, an audit protocol with independent verification and a coverage ledger, and tools for secret scanning (including git history), header checks and verified findings reports. Use when preparing for launch, reviewing code for security, handling secrets and keys, configuring headers or CORS, or auditing an app built quickly or by an AI.
---

# Security hardening

**Paths.** Every path here starts from this skill's own folder (the one holding `SKILL.md`), and `../<skill-name>/` is a neighbouring skill. Run a script by its full path while staying in the user's project folder, so output lands in the project. If a neighbouring skill is not installed, say so instead of guessing another location.

Security is a set of boring defaults applied everywhere plus a few deliberate reviews. AI-generated code is untrusted until reviewed: it tends to work on the happy path and skip the checks that stop attackers.

## Operating contract

- Probe before promising: check which tools exist (code execution, browser, ffmpeg, network) and say what you could not verify.
- Measure before judging: prefer this skill's scripts and numeric checks to eyeballing; open screenshots only for flagged problems and the final review.
- Never invent facts such as versions, prices, quotas, API shapes, legal rules or quotes. Verify them, cite the source and date, or leave a clearly marked slot.
- Pair every prohibition with its replacement and apply the replacement.
- When the `web-master` skill is available, follow its routing, precedence order and release gate. Otherwise apply this order: safety, accessibility and law; client brand; these rules; reference databases; tool defaults.

## 1. Principles

1. **Least privilege:** every key, role, database user and token has the minimum access needed.
2. **Deny by default:** routes, policies, CORS origins, firewall rules.
3. **Defence in depth:** validate in the client for users, validate on the server for safety, enforce again in the database.
4. **Secure defaults over options:** use framework protections (templating escapes, CSRF, parameterised queries) and do not bypass them.
5. **Verify claims independently:** a finding or a "fixed" claim counts only after a second pass has tried to disprove it (`references/audit-protocol.md`).
6. **Assume breach:** log, alert, rotate, back up, and know how to respond.

## 2. Baseline checklist

| Area | Requirements |
|---|---|
| Transport | HTTPS everywhere, HSTS, no mixed content, modern TLS via the host |
| Headers | CSP (nonce-based, no `unsafe-inline` scripts), `X-Content-Type-Options: nosniff`, framing protection (`frame-ancestors`), `Referrer-Policy`, `Permissions-Policy`, COOP; generate with `securityHeaders()` in `assets/security-helpers.mjs`; verify with `scripts/headers_check.py` |
| Cookies | `Secure`, `HttpOnly`, `SameSite`, `__Host-` prefix for sessions (`wm-auth-and-identity`) |
| CORS | Explicit origin allowlist; never `*` with credentials (`wm-backend-api-design`) |
| Authentication and sessions | See `wm-auth-and-identity`: hashing, reset flows, rotation, rate limits, MFA for admins |
| Authorisation | Every request checks the action and object ownership; no client-supplied roles or prices |
| Input | Schema validation at the boundary; size limits; allowlists for sorts and filters |
| Injection | Parameterised queries; no string-built SQL, shell commands, or file paths from user input; no `eval` |
| XSS | Framework escaping; no `innerHTML`/`dangerouslySetInnerHTML` with user data; sanitise rich text with a maintained library; CSP as backstop |
| CSRF | Tokens or `SameSite` plus Origin checks for cookie-authenticated writes |
| SSRF | Validate outbound URLs (`validateOutboundUrl`), resolve DNS and block private ranges (`isPrivateAddress`), no redirects to internal hosts, egress allowlists |
| File uploads | Size and type limits, verify content, random storage names (`sanitizeFilename`), private buckets, scan if untrusted, serve with safe `Content-Type` and `Content-Disposition` |
| Secrets | Never in the repo, client bundle or logs; server-side environment or a secret manager; rotate on exposure; `scripts/secret_scan.py` in CI |
| Dependencies and supply chain | `../wm-frontend-architecture/scripts/verify_deps.py`, lockfile committed, audit regularly, pin versions, review install scripts, pin CI actions to commit SHAs (`wm-git-and-ci-cd`), minimal permissions for tokens |
| Rate limiting and abuse | Limits on auth, forms, search, email/SMS, AI endpoints; bot protection on signup and checkout |
| Errors and logging | Generic errors to users; structured logs without secrets or personal data; alerts on auth and payment anomalies |
| Data | Encryption at rest and in transit, backups tested, retention limits, row-level security where used (`wm-database-and-data-modeling`) |
| Infrastructure | Private databases, no public buckets, least-privilege cloud roles, separate environments, patched images |
| Admin surfaces | Separate path, MFA, network restrictions where possible, audit logs, no default credentials |

Full checklists and header examples: `references/web-app-checklist.md` and `references/headers-and-csp.md`.

## 3. Weaknesses typical of AI-generated and vibe-coded apps

| Weakness | Check |
|---|---|
| Service or admin keys in client code or public env variables (`NEXT_PUBLIC_`, `VITE_`) | `secret_scan.py`; grep the built bundle |
| Backend-as-a-service tables without row-level security, or policies never tested | Test as an ordinary user: can I read or write another user's rows? |
| Authentication enforced only in the UI | Call the API directly without a session |
| Prices, discounts, roles or user IDs trusted from the request | Change them in the request |
| Permissive CORS `*`, open redirects, debug routes and verbose errors left on | `headers_check.py`; route review |
| Public storage buckets, predictable file URLs | Review bucket policy; try anonymous access |
| Hallucinated, typosquatted or abandoned packages | `../wm-frontend-architecture/scripts/verify_deps.py` |
| Prompt injection and key exposure in AI features | Server-side proxy, spend caps, output treated as untrusted |
| `eval`, `new Function`, shell execution with user input | Static search |
| Default or example credentials, seeded admin accounts | Search seeds and docs |
| No rate limits on login, reset, OTP and email endpoints | Hammer the endpoint in a test environment |
| Logs containing tokens, passwords or personal data | Review logging statements |

## 4. Tools

```
python3 scripts/secret_scan.py <project> --history 300     # working tree and git history
python3 scripts/headers_check.py https://staging.example.test   # headers, cookies, CORS (only sites you may test)
python3 ../wm-frontend-architecture/scripts/verify_deps.py package.json   # invented, deprecated, new or risky packages
python3 scripts/findings_report.py findings.json --out SECURITY_REPORT.md # verified report with coverage ledger
```

`secret_scan.py` masks matches and reports git-history hits (treat them as compromised: rotate first). `headers_check.py` grades headers and cookie flags. `findings_report.py` counts only independently verified findings as confirmed and lists areas that were not reviewed.

## 5. Procedure

1. **Baseline automatically:** run the tools above on the project and staging URL.
2. **Review by category** using `references/web-app-checklist.md`, reading the code paths for auth, data access, payments, uploads, outbound requests and admin features.
3. **Audit before launch** with `references/audit-protocol.md`: scope, threat model, hypotheses, evidence, independent verification, severity, fixes, coverage ledger.
4. **Fix and add regression tests** for each confirmed issue (for example a test that user A cannot read user B's order).
5. **Retest** with the same tools; record the report in the release report (`wm-legal-and-launch`).
6. **Operate:** alerts, dependency updates, key rotation schedule, backup restores, incident contacts.

## 6. If a secret leaks (first hour)

Revoke or rotate the credential immediately; check provider logs for misuse; remove it from the code; purge history if the repository is shared; redeploy; review what the credential could access; inform affected users if personal data was exposed and law requires it; write down what happened and the prevention step.

## 7. Safe testing rules

Test only systems you own or are authorised to test, preferably staging; do not run destructive tests or load tests on production without agreement; never exfiltrate real user data during testing; respect rate limits and third-party terms.

## 8. Agent pitfalls

- Declaring an app secure after one scan.
- "Fixing" by hiding UI instead of enforcing on the server.
- Adding `cors({ origin: true, credentials: true })` to silence an error.
- Committing `.env` files or pasting keys into prompts and examples.
- Disabling a security feature to make a test pass.
- Trusting a finding or a fix without independent verification.
- Leaving test credentials, debug routes and verbose errors in production.

## Assets, scripts and references

- `assets/security-helpers.mjs`: tested `buildCsp`, `securityHeaders`, `generateNonce`, `escapeHtml`, `isPrivateAddress`, `validateOutboundUrl`, `sanitizeFilename`.
- `scripts/secret_scan.py`, `scripts/headers_check.py`, `scripts/findings_report.py`.
- `references/audit-protocol.md`: multi-phase audit with independent verification and a coverage ledger.
- `references/web-app-checklist.md`: checklist by OWASP-style category.
- `references/headers-and-csp.md`: header values, CSP nonce pattern, rollout.
