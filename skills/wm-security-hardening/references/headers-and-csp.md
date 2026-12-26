# Headers and Content Security Policy

## Contents
1. Recommended headers
2. CSP with nonces
3. Rolling out CSP safely
4. Framework notes
5. Common CSP problems

## 1. Recommended headers for HTML documents

| Header | Value (starting point) | Purpose |
|---|---|---|
| `Content-Security-Policy` | see section 2 | Limits where scripts, styles, frames and connections can load from |
| `Strict-Transport-Security` | `max-age=63072000; includeSubDomains` | Forces HTTPS (add `preload` only after reading the preload requirements) |
| `X-Content-Type-Options` | `nosniff` | Stops MIME sniffing |
| `Referrer-Policy` | `strict-origin-when-cross-origin` | Limits referrer leakage |
| `Permissions-Policy` | `camera=(), microphone=(), geolocation=(), payment=()` (allow only what you use) | Disables unused powerful features |
| `Cross-Origin-Opener-Policy` | `same-origin` | Isolates the browsing context |
| `X-Frame-Options` | `DENY` | Legacy framing protection (CSP `frame-ancestors` is the modern control) |
| `Cache-Control` | `no-store` for authenticated or sensitive responses | Prevents caching of private data |

Generate them with `securityHeaders({ nonce })` from `assets/security-helpers.mjs` and verify with `scripts/headers_check.py`.

## 2. CSP with nonces

```
default-src 'self'; script-src 'self' 'nonce-<random>' 'strict-dynamic'; style-src 'self' 'nonce-<random>';
img-src 'self' data: blob:; font-src 'self'; connect-src 'self' https://api.example.test; frame-src 'none';
object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'; upgrade-insecure-requests
```

Generate a fresh nonce per response (`generateNonce()`), put it in the header and in each inline `<script nonce="...">` and `<style nonce="...">`. With `'strict-dynamic'`, scripts loaded by a nonced script are trusted, which reduces allowlist maintenance. Static sites without server logic can use hash-based CSP for inline scripts or avoid inline scripts entirely.

## 3. Rolling out CSP safely

1. Start with `Content-Security-Policy-Report-Only` and a reporting endpoint; collect violations for a week.
2. Fix legitimate violations (inline handlers, third-party scripts, fonts, images); remove what you do not need.
3. Switch to enforcement; keep reporting.
4. Review the policy whenever you add a third-party script; every allowed origin is trusted code.

## 4. Framework notes

Frameworks differ in how they inject nonces and inline scripts; follow the current framework documentation for CSP and middleware. Host-level configuration (headers files or platform settings) suits static sites; middleware suits server-rendered apps. Check that preview and production environments both apply the headers.

## 5. Common CSP problems

| Symptom | Likely cause | Fix |
|---|---|---|
| Inline script blocked | No nonce or hash | Add the nonce attribute; move scripts to files |
| Third-party widget fails | Origin not allowed in `script-src`, `connect-src` or `frame-src` | Allow only the specific origins; reconsider the widget |
| Fonts or images missing | Missing `font-src` or `img-src` origins | Self-host or add precise origins |
| Styles flash unstyled | Inline styles blocked | Nonce the style blocks or use external stylesheets |
| `eval` errors | Library uses `eval` | Replace the library; avoid `unsafe-eval` |
| Works in dev, fails in production | Headers differ between environments | Apply the same configuration everywhere |
