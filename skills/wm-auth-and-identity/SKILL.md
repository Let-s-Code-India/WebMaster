---
name: wm-auth-and-identity
description: Implements authentication and authorisation safely for websites and apps. Chooses managed auth versus library versus custom, sessions versus tokens, cookie and CSRF settings, OAuth/OIDC with PKCE, password hashing, email verification and reset flows, MFA and passkeys, roles and ownership checks, admin protection, API keys and phone OTP for India, with tested helpers for scrypt hashing, hashed tokens, cookies and redirect validation. Use when adding login, signup, social login, roles, protected routes or APIs, password reset, admin areas, or when reviewing an app's authentication and access control.
---

# Authentication and authorisation

**Paths.** Every path here starts from this skill's own folder (the one holding `SKILL.md`), and `../<skill-name>/` is a neighbouring skill. Run a script by its full path while staying in the user's project folder, so output lands in the project. If a neighbouring skill is not installed, say so instead of guessing another location.

Authentication proves who someone is; authorisation decides what they may do. Most breaches in small apps are authorisation bugs: a logged-in user reading someone else's record.

## Operating contract

- Probe before promising: check which tools exist (code execution, browser, ffmpeg, network) and say what you could not verify.
- Measure before judging: prefer this skill's scripts and numeric checks to eyeballing; open screenshots only for flagged problems and the final review.
- Never invent facts such as versions, prices, quotas, API shapes, legal rules or quotes. Verify them, cite the source and date, or leave a clearly marked slot.
- Pair every prohibition with its replacement and apply the replacement.
- When the `web-master` skill is available, follow its routing, precedence order and release gate. Otherwise apply this order: safety, accessibility and law; client brand; these rules; reference databases; tool defaults.

## 1. Decide how to build it

| Option | Choose when | Notes |
|---|---|---|
| Managed identity provider (Clerk, Auth0, Firebase Auth, Supabase Auth, cloud identity services) | Most products, small teams, quick launch | Least security work; check pricing per monthly active user, lock-in, data location, SMS costs (`wm-hosting-infra-and-cost`) |
| Maintained auth library in your framework (for example Auth.js or similar) | You want control and no per-user fee | Check the project's maintenance status and framework support before adopting; follow its security guidance |
| Custom implementation | Unusual requirements or learning | Highest risk: use the tested helpers and `references/auth-flows.md`, and get a review |
| Single sign-on (OIDC/SAML) | B2B customers need it | Usually via a provider or a library |

Never write your own cryptography. Do not store plaintext passwords, ever.

## 2. Sessions, tokens and cookies

- **Default for browser apps: server-side sessions** with a random session ID in an `HttpOnly`, `Secure`, `SameSite=Lax` (or `Strict`) cookie, ideally with the `__Host-` prefix (`sessionCookie()` in `assets/auth-helpers.mjs`). The session record lives in a database or cache; logout and revocation are immediate.
- **JWTs** suit service-to-service calls and some mobile/API cases. If you use them: short lifetime (minutes), a refresh token in an `HttpOnly` cookie or secure storage with rotation and reuse detection, verify `alg`, `iss`, `aud`, `exp`, never accept `none`, keep a revocation strategy, do not store secrets inside tokens.
- **Never keep tokens in `localStorage`** for browser apps: any XSS reads them.
- Rotate the session ID at login and privilege change; enforce idle and absolute timeouts; revoke sessions on password change and "log out everywhere".
- **CSRF:** `SameSite` cookies help but do not replace protection. For cookie-authenticated state-changing requests use CSRF tokens or require a custom header, and check `Origin`/`Referer`. APIs authenticated only by an `Authorization` header are not CSRF-prone but need CORS discipline (`wm-backend-api-design`).

## 3. Passwords

- Hash with Argon2id via a vetted library where available; otherwise scrypt (as in `hashPassword()`: per-user salt, encoded parameters, constant-time verify, `needsRehash` to upgrade later) or bcrypt. Never MD5 or plain SHA.
- Accept long passphrases (up to at least 64 characters), allow paste and password managers, no composition rules that force predictable patterns; check against breached-password lists using a privacy-preserving method; show a strength hint.
- Rate limit by account and IP; add progressive delays or CAPTCHA on repeated failures; notify users of new-device logins where sensible.
- Make failure messages uniform ("Email or password is incorrect") and keep timing similar for existing and unknown accounts (`constantWork()`).

## 4. Email flows

| Flow | Rules |
|---|---|
| Email verification | Random 256-bit token (`newToken()`), store only its hash, expire in about 24 hours, single use, verify before enabling sensitive features |
| Password reset | Respond identically whether or not the account exists; token expires in 15 to 60 minutes; single use; revoke all sessions after reset; send to the stored address only; rate limit sends |
| Magic links and OTP codes | Short expiry (5 to 15 minutes), limited attempts, hashed storage, bind to the browser session where possible, throttle resends |
| Change of email or password | Require recent authentication; notify the old address |

## 5. Social login and OAuth/OIDC

Use authorization code flow with PKCE, a random `state` and (for OIDC) a `nonce`; use a maintained library; verify ID token signature and claims; request minimal scopes; link accounts by a verified email only, never by an unverified one (prevents account takeover); allow users to unlink and to keep a password or alternate login for recovery.

## 6. MFA and passkeys

Offer TOTP and WebAuthn passkeys (via a maintained library); issue single-use recovery codes stored hashed; require step-up authentication for sensitive actions (payout details, email change); enforce MFA for admins and staff. Plan recovery carefully: it is the weakest link.

## 7. Authorisation

1. **Deny by default.** Every route and API checks the session first.
2. **Check the action** (role or permission) and **the object** (ownership or tenant). Query with both (`WHERE id = $1 AND owner_id = $2`) so a guessed ID returns 404.
3. Centralise policy in one module with tests; avoid scattering `if (user.role === 'admin')` through the code.
4. Never trust the client for roles, user IDs, prices or flags; derive identity from the session.
5. Protect admin areas separately: separate route prefix, MFA, IP or network controls where possible, audit logs.
6. Multi-tenant apps: tenant ID in every query, enforced at the database where possible (`wm-database-and-data-modeling`).
7. Validate redirect targets after login (`safeRedirect()`), never redirect to arbitrary URLs.

## 8. API keys and service credentials

Generate random keys with a visible prefix for identification, show them once, store only a hash, scope them (read-only, per resource), support rotation and revocation, log use, rate limit, and never embed them in client code.

## 9. India and phone-based login

Phone OTP is common but has costs and compliance steps: SMS sender and template registration requirements under Indian telecom regulation (DLT) and per-message pricing, delivery reliability and fraud (SMS pumping). Verify the current process with your SMS provider. Alternatives: email magic links, Google sign-in, WhatsApp-based OTP, UPI-linked identity only through a licensed provider. For OTP: 6 digits, 5 to 10 minute expiry, limited attempts, hashed storage, per-number and per-IP throttles, no OTP in URLs.

## 10. Logging, privacy and lifecycle

Log authentication events (success, failure, reset, MFA changes) without passwords or tokens; alert on anomalies; support account deletion and data export (`wm-legal-and-launch`); minimise personal data; document retention.

## 11. Tests to write

- Cannot access another user's resource by changing the ID (read, update, delete).
- Unauthenticated, wrong-role and expired-session requests are rejected.
- Login, reset and OTP endpoints are rate limited and do not reveal account existence.
- Reset tokens expire, are single use, and revoke sessions.
- Cookies carry the expected flags; logout invalidates the server session.
- Open redirects are blocked; CSRF protection rejects cross-site posts.

## 12. Agent pitfalls

- Storing a JWT in `localStorage`; long-lived tokens; trusting a role claim from the client.
- Client-side-only route guards.
- Rolling custom crypto or weak hashing; unsalted or fast hashes.
- Storing reset tokens in plain text; reset links that never expire.
- Different error messages for unknown email versus wrong password.
- Missing ownership checks (IDOR) on "my orders" style endpoints.
- Linking social accounts by unverified email.
- No rate limiting on login and OTP endpoints.

## Assets and references

- `assets/auth-helpers.mjs`: tested `hashPassword`, `verifyPassword`, `newToken`, `tokenMatches`, `sessionCookie`, `clearCookie`, `safeRedirect`, `constantWork`.
- `references/auth-flows.md`: step-by-step flows for signup, login, reset, OAuth, MFA enrolment and API keys.
