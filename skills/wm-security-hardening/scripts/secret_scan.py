#!/usr/bin/env python3
"""Find committed secrets in a project tree and, optionally, in git history (standard library only).

  python3 secret_scan.py PROJECT_DIR                 # working tree
  python3 secret_scan.py PROJECT_DIR --history 300   # also the last 300 commits (added lines on all branches)
  python3 secret_scan.py PROJECT_DIR --json

Findings are masked in the output. Treat every hit in history as compromised: rotate the credential first, then clean history.
Exit code 1 if anything is found. Pattern hits are strong leads, not proof: review each.
"""
import argparse, json, os, re, subprocess, sys

SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", ".nuxt", ".svelte-kit", "coverage", "vendor", ".venv", "venv", "__pycache__", ".turbo", ".cache"}
SKIP_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".avif", ".ico", ".pdf", ".zip", ".gz", ".mp4", ".webm", ".woff", ".woff2", ".ttf", ".otf", ".lock", ".map", ".svg"}
SKIP_NAMES = {"package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lockb", "poetry.lock"}
PATTERNS = [
    ("aws-access-key-id", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("private-key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP |ENCRYPTED )?PRIVATE KEY-----")),
    ("stripe-live-secret", re.compile(r"\b[sr]k_live_[0-9a-zA-Z]{16,}\b")),
    ("slack-token", re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{10,}\b")),
    ("github-token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b|\bgithub_pat_[A-Za-z0-9_]{40,}\b")),
    ("google-api-key", re.compile(r"\bAIza[0-9A-Za-z\-_]{35}\b")),
    ("sendgrid-key", re.compile(r"\bSG\.[A-Za-z0-9_\-]{16,}\.[A-Za-z0-9_\-]{16,}\b")),
    ("jwt-like-service-role", re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\b")),
    ("database-url-with-password", re.compile(r"\b(?:postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis)://[^\s:@/]+:[^\s@/]{4,}@[^\s]+")),
    ("generic-secret-assignment", re.compile(r"""(?i)\b(?:api[_-]?key|secret|token|passwd|password|private[_-]?key)\b['"]?\s*[:=]\s*['"]([A-Za-z0-9_\-/+=.]{20,})['"]""")),
]
PLACEHOLDER = re.compile(r"(?i)your[_-]|xxxx|example|changeme|placeholder|<[^>]+>|\$\{|process\.env|import\.meta|dummy|sample|\.\.\.|test_|_test\b|fake")
PUBLIC_ENV = re.compile(r"\b(?:NEXT_PUBLIC|VITE|REACT_APP|PUBLIC|NUXT_PUBLIC|EXPO_PUBLIC|GATSBY)_[A-Z0-9_]*(?:SECRET|PRIVATE|SERVICE_ROLE|PASSWORD|API_SECRET)[A-Z0-9_]*\b")


def mask(s):
    s = s.strip()
    return s[:4] + "..." + s[-2:] if len(s) > 10 else "***"


def scan_text(text, where, out):
    for i, line in enumerate(text.splitlines(), 1):
        if len(line) > 2000:
            continue
        for name, rx in PATTERNS:
            m = rx.search(line)
            if not m:
                continue
            if name in ("generic-secret-assignment", "jwt-like-service-role", "database-url-with-password") and PLACEHOLDER.search(line):
                continue
            out.append({"type": name, "where": f"{where}:{i}", "match": mask(m.group(1) if m.groups() else m.group(0))})
        m = PUBLIC_ENV.search(line)
        if m:
            out.append({"type": "secret-name-exposed-to-browser", "where": f"{where}:{i}", "match": m.group(0)})


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--history", type=int, default=0, metavar="N", help="also scan added lines of the last N commits on all branches")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    root = os.path.abspath(a.project)
    found = []
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in fn:
            p = os.path.join(dp, f)
            if os.path.splitext(f)[1].lower() in SKIP_EXT or f in SKIP_NAMES:
                continue
            if re.fullmatch(r"\.env(\.[\w-]+)?", f) and not re.search(r"example|sample|template", f):
                found.append({"type": "env-file-present", "where": os.path.relpath(p, root), "match": f})
            try:
                if os.path.getsize(p) > 1_500_000:
                    continue
                scan_text(open(p, encoding="utf-8", errors="ignore").read(), os.path.relpath(p, root), found)
            except Exception:
                continue
    hist = 0
    if a.history and os.path.isdir(os.path.join(root, ".git")):
        r = subprocess.run(["git", "-C", root, "log", "--all", f"-n{a.history}", "-p", "--no-color", "--pretty=format:@@commit %h"], capture_output=True, text=True, errors="ignore")
        commit, buf = "?", []
        for line in r.stdout.splitlines():
            if line.startswith("@@commit "):
                commit = line.split()[1]
            elif line.startswith("+") and not line.startswith("+++"):
                buf.append((commit, line[1:]))
        for c, line in buf:
            tmp = []
            scan_text(line, f"history:{c}", tmp)
            for t in tmp:
                t["where"] = f"git history, commit {c}"
                found.append(t)
                hist += 1
    seen, uniq = set(), []
    for f in found:
        k = (f["type"], f["where"], f["match"])
        if k not in seen:
            seen.add(k); uniq.append(f)
    if a.json:
        print(json.dumps({"findings": uniq}, indent=2))
    else:
        for f in uniq:
            print(f"{f['type']:<34} {f['where']:<46} {f['match']}")
        print(f"\n{len(uniq)} finding(s)" + (f" ({hist} in git history)" if hist else ""))
        if uniq:
            print("Rotate every credential listed, then remove it from the code and history, and move secrets to server-side environment or a secret manager.")
    return 1 if uniq else 0


if __name__ == "__main__":
    sys.exit(main())
