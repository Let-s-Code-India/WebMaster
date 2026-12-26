#!/usr/bin/env python3
"""Tests for wm-security-hardening scripts: secret_scan (tree + git history), headers_check (local server), findings_report."""
import http.server, json, os, shutil, socketserver, subprocess, sys, tempfile, threading

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
S = os.path.join(ROOT, "skills", "wm-security-hardening", "scripts")
PY = sys.executable
ok = True


def check(name, cond, extra=""):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name, extra)


def run(*a):
    return subprocess.run([PY, *a], capture_output=True, text=True, timeout=120)


# ---------- secret_scan
tmp = tempfile.mkdtemp()
proj = os.path.join(tmp, "p"); os.makedirs(os.path.join(proj, "src"))
g = lambda *c: subprocess.run(["git", "-C", proj, *c], capture_output=True)  # noqa: E731
g("init", "-q"); g("config", "user.email", "t@t"); g("config", "user.name", "t")
open(os.path.join(proj, "src", "a.js"), "w").write('const k = "AIza' + "SyA1234567890abcdefghijklmnopqrstuv" + '";\n')
open(os.path.join(proj, "src", "cfg.txt"), "w").write("DATABASE_URL=postgres" ":" "//app:Tr0ub4dor3xyz@db.internal:5432/app\nNEXT_PUBLIC_" "SERVICE_ROLE_KEY=abc\n")
open(os.path.join(proj, ".env"), "w").write("X=1\n")
g("add", "-A"); g("commit", "-qm", "oops")
g("rm", "-q", "--cached", ".env"); open(os.path.join(proj, "src", "a.js"), "w").write("// removed\n"); g("commit", "-qam", "clean")
r = run(os.path.join(S, "secret_scan.py"), proj, "--history", "10", "--json")
types = {(f["type"], "history" in f["where"]) for f in json.loads(r.stdout)["findings"]}
check("secret_scan: working-tree findings (env file, DB URL, public secret name)", {("env-file-present", False), ("database-url-with-password", False), ("secret-name-exposed-to-browser", False)} <= types, str(types))
check("secret_scan: key removed from the tree is still found in git history", ("google-api-key", True) in types, str(types))
check("secret_scan: exit code 1 when findings exist", r.returncode == 1)
clean = os.path.join(tmp, "c"); os.makedirs(clean); open(os.path.join(clean, "x.js"), "w").write("const a = process.env.KEY;\n")
check("secret_scan: clean project exits 0", run(os.path.join(S, "secret_scan.py"), clean).returncode == 0)

# ---------- headers_check against a local server
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        self.send_response(200)
        if self.path == "/good":
            self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self' 'nonce-abc'; frame-ancestors 'none'")
            self.send_header("X-Content-Type-Options", "nosniff"); self.send_header("Referrer-Policy", "no-referrer"); self.send_header("Permissions-Policy", "camera=()")
            self.send_header("Set-Cookie", "__Host-session=abc; Path=/; Secure; HttpOnly; SameSite=Lax")
        else:
            self.send_header("Server", "nginx/1.18.0"); self.send_header("Access-Control-Allow-Origin", "*"); self.send_header("Access-Control-Allow-Credentials", "true")
            self.send_header("Set-Cookie", "session=abc; Path=/")
        self.send_header("Content-Length", "2"); self.end_headers(); self.wfile.write(b"ok")


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(("127.0.0.1", 0), H); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
rg = run(os.path.join(S, "headers_check.py"), f"http://127.0.0.1:{port}/good")
check("headers_check: well-configured response passes", rg.returncode == 0, rg.stdout[-300:])
rb = run(os.path.join(S, "headers_check.py"), f"http://127.0.0.1:{port}/bad", "--json")
res = {x["check"]: x["level"] for x in json.loads(rb.stdout)["results"]}
check("headers_check: flags missing CSP, nosniff, CORS wildcard with credentials, weak cookie", res.get("Content-Security-Policy") == "FAIL" and res.get("X-Content-Type-Options") == "FAIL" and res.get("CORS") == "FAIL" and res.get("Cookie session") == "FAIL" and rb.returncode == 1, str(res))
srv.shutdown()

# ---------- findings_report
f = {"scope": "demo", "coverage": [{"area": "auth", "status": "reviewed"}, {"area": "payments", "status": "not-reviewed"}],
     "findings": [
        {"id": "F1", "title": "IDOR on orders", "severity": "high", "category": "access-control", "location": "api/orders.js:40", "evidence": "GET /orders/2 as user 1 returns order", "fix": "scope by owner", "status": "confirmed", "found_by": "finder", "verification": {"verifier": "reviewer", "result": "confirmed", "notes": "reproduced"}},
        {"id": "F2", "title": "XSS in comments", "severity": "high", "category": "xss", "location": "ui.js:9", "evidence": "innerHTML of user text", "fix": "escape", "status": "confirmed", "found_by": "finder"},
        {"id": "F3", "title": "Missing HSTS", "severity": "low", "category": "headers", "location": "server", "evidence": "no header", "status": "disproved", "verification": {"verifier": "reviewer", "result": "disproved", "notes": "set at CDN"}}]}
fp = os.path.join(tmp, "f.json"); json.dump(f, open(fp, "w"))
r = run(os.path.join(S, "findings_report.py"), fp, "--out", os.path.join(tmp, "R.md"))
md = open(os.path.join(tmp, "R.md")).read()
check("findings_report: only independently verified findings count as confirmed", "Confirmed (independently verified): **1**" in md and "Unverified claims: **1**" in md, md[:200])
check("findings_report: lists unreviewed coverage and exits 1 for a confirmed high finding", "Not fully reviewed" in md and "payments" in md and r.returncode == 1)
shutil.rmtree(tmp, ignore_errors=True)
print("ALL SECURITY TOOL TESTS PASS" if ok else "SOME FAILED")
sys.exit(0 if ok else 1)
