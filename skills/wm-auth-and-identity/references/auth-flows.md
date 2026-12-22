# Auth flows

Step-by-step flows to implement or to check against a library's behaviour.

## Contents
1. Signup with email verification
2. Login
3. Logout and revocation
4. Password reset
5. OAuth/OIDC login
6. TOTP enrolment and login
7. API key lifecycle
8. Authorisation middleware sketch
9. Session table sketch

## 1. Signup with email verification

1. Validate email and password; check breached-password list; rate limit by IP.
2. Create the user as unverified with `hashPassword()`; respond with a neutral message (do not reveal existing accounts).
3. `newToken()`: store `hash`, user ID and expiry (about 24 hours); email the link containing `token`.
4. On click: look up by `hashToken(token)`, check expiry and single use, mark the email verified, delete the token, start a session.

## 2. Login

1. Rate limit (per account and per IP); load the user (or a dummy record to keep timing similar).
2. `verifyPassword()`; on failure return the uniform message; log the attempt.
3. If `needsRehash`, store the new hash.
4. If MFA is enabled, create a partial session that only allows the MFA step.
5. On success create a new session ID (rotate), set the cookie (`sessionCookie('__Host-session', id)`), record device and time.
6. Redirect with `safeRedirect(next)`.

## 3. Logout and revocation

Delete the server-side session, clear the cookie (`clearCookie`), and on "log out everywhere" delete all sessions for the user. Also revoke sessions on password change, email change and suspected compromise.

## 4. Password reset

1. Request: respond with the same message whether or not the email exists; if it exists, create a reset token (hash stored, 15 to 60 minute expiry) and send the link.
2. Open link: show the form only if the token is valid; do not log the token in URLs, analytics or referrers (set `Referrer-Policy: no-referrer` on that page).
3. Submit: validate the new password, store the new hash, delete the token, revoke all sessions, notify the user by email, and sign in or ask to log in.

## 5. OAuth/OIDC login

1. Generate `state`, `nonce` and a PKCE `code_verifier`; store them in the pre-login session; redirect to the provider with `code_challenge`.
2. Callback: verify `state`; exchange the code with the verifier; verify the ID token (signature, issuer, audience, expiry, nonce).
3. Find an account by the provider's stable subject ID; if none, link or create using the verified email only; ask for confirmation before linking to an existing password account.
4. Start a session as in login.

## 6. TOTP enrolment and login

Enrol: generate a secret, show a QR code and manual key, require a valid code to activate, generate 8 to 10 single-use recovery codes and store their hashes. Login: after the password, accept a code with a 30-second step and one step of tolerance, limit attempts, mark codes used within the window to stop replays. Passkeys: use a maintained WebAuthn library; support multiple credentials and a recovery path.

## 7. API key lifecycle

Create: random key `wm_live_<random>`; show once; store hash and metadata (owner, scopes, created, last used). Use: hash the presented key, look up, check scopes and status. Rotate: issue a new key, allow overlap, revoke the old. Revoke immediately on request or leak. Alert on use from unusual locations.

## 8. Authorisation middleware sketch

```js
export function requireUser(handler) {
  return async (req, ctx) => {
    const user = await getSessionUser(req);            // null when missing/expired
    if (!user) return unauthorized();                  // 401
    return handler(req, { ...ctx, user });
  };
}
export const can = (user, action, resource) => policy[action]?.(user, resource) === true;   // deny by default
// in a handler:
const order = await db.orders.findFirst({ where: { id, ownerId: ctx.user.id } });
if (!order) return notFound();                          // 404 hides existence
```

## 9. Session table sketch

```sql
CREATE TABLE sessions (
  id_hash       text PRIMARY KEY,         -- hash of the random session id stored in the cookie
  user_id       uuid NOT NULL REFERENCES users (id) ON DELETE CASCADE,
  created_at    timestamptz NOT NULL DEFAULT now(),
  last_seen_at  timestamptz NOT NULL DEFAULT now(),
  expires_at    timestamptz NOT NULL,
  ip            inet,
  user_agent    text
);
CREATE INDEX sessions_user_idx ON sessions (user_id);
```
