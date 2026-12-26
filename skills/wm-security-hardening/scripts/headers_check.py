#!/usr/bin/env python3
"""Check security headers and cookie flags of a running site (standard library only).

  python3 headers_check.py http://localhost:3000
  python3 headers_check.py https://example.com --json

Reports presence and quality of CSP, HSTS (HTTPS only), nosniff, framing protection, referrer and permissions policies,
cookie attributes (Secure, HttpOnly, SameSite), CORS wildcard with credentials, and information-leaking headers.
Exit code 1 on any FAIL. Only test sites you own or are authorised to test.
"""
import argparse, json, sys, urllib.request, urllib.error


def fetch(url):
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k):
            return None
    opener = urllib.request.build_opener(NoRedirect)
    req = urllib.request.Request(url, headers={"User-Agent": "web-master-headers-check", "Origin": "https://example.invalid"})
    try:
        r = opener.open(req, timeout=15)
    except urllib.error.HTTPError as e:
        r = e
    return r.status if hasattr(r, "status") else r.code, r.headers


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    status, h = fetch(a.url)
    get = lambda k: h.get(k)  # noqa: E731
    https = a.url.lower().startswith("https://")
    R = []

    def add(level, name, detail, fix=""):
        R.append({"level": level, "check": name, "detail": detail, "fix": fix})

    csp = get("Content-Security-Policy")
    if not csp:
        add("FAIL", "Content-Security-Policy", "missing", "Add a strict CSP with nonces; start from assets/security-helpers.mjs buildCsp().")
    else:
        weak = [t for t in ("'unsafe-inline'", "'unsafe-eval'") if t in csp.split("script-src")[-1].split(";")[0]] if "script-src" in csp else []
        add("WARN" if weak or "default-src" not in csp else "PASS", "Content-Security-Policy", ("weak script sources: " + ", ".join(weak)) if weak else "present", "Remove unsafe-inline/unsafe-eval for scripts; use nonces or hashes.")
        add("PASS" if ("frame-ancestors" in csp) else "WARN", "CSP frame-ancestors", "present" if "frame-ancestors" in csp else "missing", "Add frame-ancestors 'none' (or 'self').")
    if https:
        hsts = get("Strict-Transport-Security")
        add("PASS" if hsts and "max-age=" in hsts else "FAIL", "Strict-Transport-Security", hsts or "missing", "Add max-age=63072000; includeSubDomains after confirming HTTPS everywhere.")
    else:
        add("INFO", "Strict-Transport-Security", "skipped (HTTP URL)")
    add("PASS" if (get("X-Content-Type-Options") or "").lower() == "nosniff" else "FAIL", "X-Content-Type-Options", get("X-Content-Type-Options") or "missing", "Set nosniff.")
    frame = get("X-Frame-Options") or ("csp" if csp and "frame-ancestors" in csp else None)
    add("PASS" if frame else "WARN", "Framing protection", frame or "missing", "Use CSP frame-ancestors (and X-Frame-Options for old browsers).")
    add("PASS" if get("Referrer-Policy") else "WARN", "Referrer-Policy", get("Referrer-Policy") or "missing", "Set strict-origin-when-cross-origin or stricter.")
    add("PASS" if get("Permissions-Policy") else "WARN", "Permissions-Policy", get("Permissions-Policy") or "missing", "Disable unused features (camera, microphone, geolocation, payment).")
    for hdr in ("Server", "X-Powered-By"):
        v = get(hdr)
        if v and any(ch.isdigit() for ch in v):
            add("WARN", f"{hdr} discloses version", v, "Remove or genericise version banners.")
    aco, acc = get("Access-Control-Allow-Origin"), get("Access-Control-Allow-Credentials")
    if aco == "*" and (acc or "").lower() == "true":
        add("FAIL", "CORS", "wildcard origin with credentials", "Use an explicit origin allowlist.")
    elif aco == "*":
        add("WARN", "CORS", "wildcard origin (fine only for public, unauthenticated data)", "Restrict to known origins if any data is private.")
    elif aco:
        add("INFO", "CORS", f"reflects/allows {aco}")
    cookies = h.get_all("Set-Cookie") or []
    for c in cookies:
        name = c.split("=", 1)[0]
        low = c.lower()
        miss = [f for f, ok in (("Secure", "secure" in low or not https), ("HttpOnly", "httponly" in low), ("SameSite", "samesite" in low)) if not ok]
        add("FAIL" if miss and any(k in name.lower() for k in ("sess", "auth", "token", "sid")) else ("WARN" if miss else "PASS"), f"Cookie {name}", "missing: " + ", ".join(miss) if miss else "flags ok", "Set Secure, HttpOnly and SameSite on session and auth cookies.")
    if not cookies:
        add("INFO", "Cookies", "none set on this response")
    if a.json:
        print(json.dumps({"status": status, "results": R}, indent=2))
    else:
        print(f"HTTP {status} {a.url}")
        for r in R:
            print(f"{r['level']:<5} {r['check']:<28} {r['detail']}" + (f"\n        fix: {r['fix']}" if r["level"] in ("FAIL", "WARN") else ""))
    return 1 if any(r["level"] == "FAIL" for r in R) else 0


if __name__ == "__main__":
    sys.exit(main())
