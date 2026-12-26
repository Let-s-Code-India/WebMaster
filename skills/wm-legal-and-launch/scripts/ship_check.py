#!/usr/bin/env python3
"""Release gate for a web project: automated pre-launch checks and a RELEASE_REPORT.md.

  python3 ship_check.py PROJECT_DIR [--out RELEASE_REPORT.md] [--json]

Verdicts:  BLOCKED (any FAIL)  |  READY WITH WARNINGS  |  READY.
This script verifies what files can prove. It cannot prove visual quality, real-device behaviour, legal
correctness or production performance; the report lists those as MANUAL items. Never call a project
"ready" in conversation without showing this report. Python 3.8+, standard library only.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys

SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", ".nuxt", ".svelte-kit", ".output", "coverage", ".turbo", ".cache", "__pycache__", ".venv", "venv", "vendor"}
TEXT_EXT = {".html", ".htm", ".css", ".scss", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".vue", ".svelte", ".astro", ".json", ".md", ".mdx",
            ".yml", ".yaml", ".toml", ".env", ".txt", ".py", ".rb", ".go", ".php", ".sql", ".conf", ".ini", ".sh", ""}
LOCKS = {"package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lockb", "bun.lock", "poetry.lock", "Pipfile.lock", "uv.lock", "composer.lock", "Gemfile.lock", "go.sum", "Cargo.lock"}
SECRETS = [
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Private key block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----")),
    ("Stripe live key", re.compile(r"\b[sr]k_live_[0-9a-zA-Z]{16,}\b")),
    ("Slack token", re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{10,}\b")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z\-_]{35}\b")),
    ("Generic secret assignment", re.compile(r"(?i)\b(?:api[_-]?key|secret|token|passwd|password)\b\s*[:=]\s*['\"]([A-Za-z0-9_\-/+=]{20,})['\"]")),
]
PLACEHOLDER_HINT = re.compile(r"(?i)your[_-]|xxxx|example|changeme|placeholder|<|\$\{|process\.env|dummy|sample|test")
PUBLIC_SECRET = re.compile(r"\b(?:NEXT_PUBLIC|VITE|REACT_APP|PUBLIC|NUXT_PUBLIC|EXPO_PUBLIC)_[A-Z0-9_]*(?:SECRET|PRIVATE|SERVICE_ROLE|PASSWORD|API_SECRET)[A-Z0-9_]*\b")


def walk(root):
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in fn:
            yield os.path.join(dp, f)


def read(p, limit=400_000):
    try:
        with open(p, encoding="utf-8", errors="ignore") as f:
            return f.read(limit)
    except Exception:
        return ""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--out", default=None, help="write markdown report here (default: PROJECT/RELEASE_REPORT.md)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    root = os.path.abspath(a.project)
    files = list(walk(root))
    rel = lambda p: os.path.relpath(p, root)  # noqa: E731
    names = {rel(p).lower() for p in files}
    base = {os.path.basename(p).lower() for p in files}
    R = []

    def add(level, check, detail, fix=""):
        R.append({"level": level, "check": check, "detail": detail, "fix": fix})

    # --- repo hygiene
    gi = read(os.path.join(root, ".gitignore"))
    if not gi:
        add("FAIL", "gitignore", ".gitignore missing", "Add one ignoring node_modules, build output and .env*.")
    else:
        miss = [x for x in (".env", "node_modules") if x not in gi]
        add("PASS" if not miss else "FAIL", "gitignore", "covers .env and node_modules" if not miss else f"does not ignore {miss}", "Add the missing patterns before committing.")
    envs = [rel(p) for p in files if re.fullmatch(r"\.env(\.[\w-]+)?", os.path.basename(p)) and not re.search(r"example|sample|template", os.path.basename(p))]
    add("PASS" if not envs else "FAIL", "committed .env files", ", ".join(envs) or "none", "Remove from the repo, rotate every secret inside, keep only .env.example.")
    uses_env = any(re.search(r"process\.env|import\.meta\.env|os\.environ", read(p, 60_000)) for p in files if os.path.splitext(p)[1] in {".js", ".ts", ".tsx", ".jsx", ".mjs", ".py", ".vue", ".svelte", ".astro"})
    if uses_env:
        has_ex = any(re.search(r"example|sample|template", b) and b.startswith(".env") for b in base)
        add("PASS" if has_ex else "WARN", ".env.example", "present" if has_ex else "env vars are used but no .env.example documents them", "List every variable name (no values).")
    # --- secrets
    hits = []
    for p in files:
        ext = os.path.splitext(p)[1].lower()
        if os.path.basename(p) in LOCKS or ext not in TEXT_EXT or os.path.getsize(p) > 1_500_000:
            continue
        txt = read(p)
        for label, rx in SECRETS:
            for m in rx.finditer(txt):
                val = m.group(1) if m.groups() else m.group(0)
                if label == "Generic secret assignment" and PLACEHOLDER_HINT.search(m.group(0)):
                    continue
                hits.append(f"{label} in {rel(p)}:{txt.count(chr(10), 0, m.start()) + 1}")
        for m in PUBLIC_SECRET.finditer(txt):
            hits.append(f"secret-looking variable exposed to the browser ({m.group(0)}) in {rel(p)}")
    add("PASS" if not hits else "FAIL", "secrets in source", "none found" if not hits else "; ".join(sorted(set(hits))[:8]),
        "Revoke and rotate immediately, move to server-side env, purge from git history.")
    # --- legal
    legal_files = [p for p in files if re.search(r"privacy|terms|tos|cookie|refund", os.path.basename(p), re.I)]
    all_text = "\n".join(read(p, 80_000).lower() for p in files if os.path.splitext(p)[1] in {".html", ".htm", ".tsx", ".jsx", ".vue", ".svelte", ".astro", ".md", ".mdx"})
    priv = any("privacy" in rel(p).lower() for p in legal_files) or "privacy policy" in all_text
    terms = any(re.search(r"terms|tos", rel(p).lower()) for p in legal_files) or "terms of service" in all_text or "terms and conditions" in all_text
    add("PASS" if priv else "FAIL", "privacy policy", "found" if priv else "missing", "Create it from the privacy-policy template in the wm-legal-and-launch skill and link it in the footer.")
    add("PASS" if terms else "WARN", "terms of service", "found" if terms else "missing", "Create it from the template; required for accounts, payments and user content.")
    open_ph = []
    for p in files:
        if os.path.splitext(p)[1] in {".md", ".html", ".mdx", ".tsx", ".jsx", ".txt"}:
            n = len(re.findall(r"\[\[[A-Z0-9_ :\-]{3,}\]\]", read(p)))
            if n:
                open_ph.append(f"{rel(p)} ({n})")
    add("PASS" if not open_ph else "WARN", "open [[PLACEHOLDER]] slots", "none" if not open_ph else ", ".join(open_ph[:8]), "Fill every slot (entity name, address, contact, jurisdiction) and have a lawyer review legal pages.")
    # --- content hygiene
    junk = 0
    for p in files:
        if os.path.splitext(p)[1].lower() in {".html", ".htm", ".tsx", ".jsx", ".vue", ".svelte", ".astro", ".md", ".mdx", ".js", ".ts"}:
            t = read(p)
            junk += len(re.findall(r"(?i)lorem ipsum|\bTODO\b|\bFIXME\b|your-domain|yourcompany|example\.com", t))
    add("PASS" if junk == 0 else "WARN", "placeholder content / TODOs", f"{junk} occurrence(s)", "Replace with real content or remove.")
    logs = sum(len(re.findall(r"console\.log\(|\bdebugger\b", read(p))) for p in files if os.path.splitext(p)[1] in {".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte"} and not re.search(r"test|spec|stories", rel(p), re.I))
    add("PASS" if logs <= 5 else "WARN", "debug statements", f"{logs} console.log/debugger", "Remove or route through a logger with levels.")
    risky = sum(len(re.findall(r"dangerouslySetInnerHTML|\.innerHTML\s*=|\beval\(|document\.write\(", read(p))) for p in files if os.path.splitext(p)[1] in {".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte", ".astro"})
    add("PASS" if risky == 0 else "WARN", "XSS-prone APIs", f"{risky} use(s) of innerHTML/eval/dangerouslySetInnerHTML", "Review each; sanitise with a vetted library or avoid.")
    mixed = sum(len(re.findall(r"""(?:src|href)\s*=\s*['"]http://(?!localhost|127\.0\.0\.1)""", read(p))) for p in files if os.path.splitext(p)[1] in {".html", ".htm", ".tsx", ".jsx", ".vue", ".svelte", ".astro"})
    add("PASS" if mixed == 0 else "WARN", "insecure http:// resources", f"{mixed}", "Use https:// everywhere.")
    # --- site essentials
    index = next((p for p in files if os.path.basename(p).lower() == "index.html"), None)
    if index:
        t = read(index)
        for label, rx in (("title", r"<title>[^<]{5,}"), ("meta description", r'<meta[^>]+name=["\']description'), ("viewport", r'<meta[^>]+name=["\']viewport'), ("html lang", r"<html[^>]+lang=")):
            add("PASS" if re.search(rx, t, re.I) else "WARN", f"index.html {label}", "present" if re.search(rx, t, re.I) else "missing", "Fix in the document head.")
    add("PASS" if "robots.txt" in base else "WARN", "robots.txt", "present" if "robots.txt" in base else "missing", "Add robots.txt (and reference the sitemap).")
    add("PASS" if any(re.match(r"sitemap.*\.(xml|ts|js)$", b) for b in base) else "WARN", "sitemap", "present" if any(re.match(r"sitemap.*\.(xml|ts|js)$", b) for b in base) else "missing", "Generate sitemap.xml (framework plugin or script).")
    has404 = "404.html" in base or any(re.search(r"(^|/)(404|not-found)\.(tsx|jsx|js|ts|vue|astro|svelte|html)$", n) for n in names)
    add("PASS" if has404 else "WARN", "404 page", "present" if has404 else "missing", "Add a helpful custom 404 with navigation back.")
    sec_files = [p for p in files if re.search(r"(_headers|vercel\.json|netlify\.toml|next\.config|middleware|nginx|caddyfile|server\.|firebase\.json|wrangler)", os.path.basename(p), re.I)]
    sec = any(re.search(r"content-security-policy|strict-transport-security|x-content-type-options", read(p), re.I) for p in sec_files)
    add("PASS" if sec else "WARN", "security headers", "configured" if sec else "no CSP/HSTS/nosniff configuration found in repo", "Set headers at the host or in middleware (see wm-security-hardening).")
    # --- engineering
    wf = [p for p in files if ".github/workflows/" in p.replace("\\", "/")]
    add("PASS" if wf else "WARN", "CI workflow", f"{len(wf)} workflow file(s)" if wf else "none", "Add CI: install, lint, typecheck, test, build.")
    pkg = os.path.join(root, "package.json")
    if os.path.exists(pkg):
        try:
            sc = json.loads(read(pkg)).get("scripts", {})
        except Exception:
            sc = {}
        add("PASS" if "build" in sc else "WARN", "package.json build script", "present" if "build" in sc else "missing", "Add a build script.")
        add("PASS" if "test" in sc else "WARN", "package.json test script", "present" if "test" in sc else "missing", "Add at least smoke tests.")
        add("PASS" if any(os.path.basename(p) in LOCKS for p in files) else "WARN", "lockfile", "present" if any(os.path.basename(p) in LOCKS for p in files) else "missing", "Commit the lockfile for reproducible installs.")
    add("PASS" if "readme.md" in base else "WARN", "README", "present" if "readme.md" in base else "missing", "Document setup, env vars, scripts, deploy.")
    add("PASS" if any(b.startswith("license") for b in base) else "WARN", "LICENSE", "present" if any(b.startswith("license") for b in base) else "missing", "Choose a licence (or state proprietary).")
    big = [f"{rel(p)} ({os.path.getsize(p) // 1024 // 1024} MB)" for p in files if os.path.getsize(p) > 5 * 1024 * 1024]
    add("PASS" if not big else "WARN", "large files", "none over 5 MB" if not big else ", ".join(big[:5]), "Compress, move to object storage/CDN, or use Git LFS.")

    levels = [r["level"] for r in R]
    verdict = "BLOCKED" if "FAIL" in levels else ("READY WITH WARNINGS" if "WARN" in levels else "READY")
    manual = [
        "Visual QA on real phones and a desktop (spacing, imagery, motion feel)",
        "Keyboard-only and screen-reader pass on the main flows",
        "Performance on a throttled mobile network (Lighthouse or WebPageTest)",
        "Legal pages reviewed by a qualified lawyer for the operating jurisdictions",
        "Payment flow with test cards, failed payment, refund and webhook retry",
        "Email deliverability (SPF, DKIM, DMARC) and password-reset flow",
        "Backup and restore drill; uptime and error monitoring connected",
    ]
    if a.json:
        print(json.dumps({"verdict": verdict, "results": R, "manual": manual}, indent=2))
    else:
        for r in R:
            print(f"{r['level']:<5} {r['check']:<28} {r['detail']}" + (f"\n        fix: {r['fix']}" if r["level"] != "PASS" and r["fix"] else ""))
        print(f"\nVERDICT: {verdict}")
    out = a.out or os.path.join(root, "RELEASE_REPORT.md")
    md = [f"# Release report\n", f"Project: `{os.path.basename(root)}`  |  Generated: {dt.datetime.now():%Y-%m-%d %H:%M}  |  **Verdict: {verdict}**\n",
          "| Result | Check | Detail |", "|---|---|---|"]
    md += [f"| {r['level']} | {r['check']} | {r['detail'].replace('|', '/')} |" for r in R]
    todo = [r for r in R if r["level"] in ("FAIL", "WARN")]
    if todo:
        md += ["\n## To fix"] + [f"- **{r['level']} {r['check']}**: {r['fix']}" for r in todo]
    md += ["\n## Manual verification still required (automation cannot prove these)"] + [f"- [ ] {m}" for m in manual]
    try:
        with open(out, "w") as f:
            f.write("\n".join(md) + "\n")
        print(f"report written: {out}")
    except Exception as e:
        print("could not write report:", e)
    return 1 if verdict == "BLOCKED" else 0


if __name__ == "__main__":
    sys.exit(main())
