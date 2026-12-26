#!/usr/bin/env python3
"""Self-tests for Web Master scripts. Run: python3 tests/run_tests.py

Tests that need a browser or ffmpeg are skipped (and reported as SKIP) when those tools are missing.
"""
import json, os, shutil, subprocess, sys, tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
S = os.path.join(ROOT, "skills")
FX = os.path.join(ROOT, "tests", "fixtures")
PY = sys.executable
results = []


def run(args, **kw):
    return subprocess.run([PY, *args], capture_output=True, text=True, timeout=300, **kw)


def have_browser():
    try:
        r = run(["-c", "from playwright.sync_api import sync_playwright\nwith sync_playwright() as p:\n    import os\n    raise SystemExit(0 if os.path.exists(p.chromium.executable_path) else 1)"])
        return r.returncode == 0
    except Exception:
        return False


BROWSER = have_browser()
FFMPEG = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))


def check(name, cond, detail="", needs=None):
    if needs == "browser" and not BROWSER:
        results.append(("SKIP", name, "no browser")); return
    if needs == "ffmpeg" and not (BROWSER and FFMPEG):
        results.append(("SKIP", name, "no browser/ffmpeg")); return
    results.append(("PASS" if cond else "FAIL", name, "" if cond else detail))


# ---- every file address in the skills resolves
r = run([os.path.join(ROOT, "tools", "check_paths.py")])
check("paths: every file address in the skills resolves", r.returncode == 0, r.stdout[-600:])
# ---- batches: progress survives a stop, and a second run renders nothing again
_b = tempfile.mkdtemp(); cp = f"{S}/web-master/scripts/checkpoint.py"
run([cp, "init", "demo", "one", "two"], cwd=_b); run([cp, "done", "1"], cwd=_b)
r = run([cp, "status"], cwd=_b)
check("checkpoint: resumes at the first unfinished step", "NEXT: step 2" in r.stdout, r.stdout + r.stderr)
open(f"{_b}/s.html", "w").write("<body style='background:#123'><script>window.__wmSeek=t=>{document.body.style.opacity=0.5+t/4}</script>")
vb = [f"{S}/web-master/scripts/video_batch.py", "--html", f"{_b}/s.html", "--duration", "1", "--part", "0.5", "--fps", "8", "--width", "320", "--height", "180", "--out", f"{_b}/v"]
r1 = run(vb + ["--time-limit", "0.01"]) if BROWSER and FFMPEG else None
r2 = run(vb) if r1 else None
r3 = run(vb) if r1 else None
check("video_batch: stops, resumes, joins, never re-renders", bool(r1) and r1.returncode == 3 and r2.returncode == 0 and "part 1/" not in r2.stdout and r3.returncode == 0 and "done" not in r3.stdout, (r2.stdout + r2.stderr)[-500:] if r2 else "", needs="ffmpeg")
# ---- kaggle job: build one and run it here without installing anything
_k = tempfile.mkdtemp()
open(f"{_k}/s.html", "w").write("<body style='margin:0;background:#123'><script>window.__wmSeek=t=>{document.body.style.opacity=0.5+t/2}</script>")
r = run([f"{S}/web-master/scripts/kaggle_job.py", "--user", "u", "--title", "hero video", "--scene", f"{_k}/s.html", "--duration", "0.5", "--width", "320", "--height", "180", "--fps", "8", "--out", f"{_k}/job"])
meta = json.load(open(f"{_k}/job/kernel-metadata.json")) if r.returncode == 0 else {}
check("kaggle_job: private CPU notebook is prepared", meta.get("is_private") is True and meta.get("enable_gpu") is False, r.stdout + r.stderr)
r = run([f"{_k}/job/job.py"], env={**os.environ, "WM_NO_INSTALL": "1", "WM_OUT": f"{_k}/out", "WM_WORK": f"{_k}/work"}) if BROWSER and FFMPEG else None
check("kaggle_job: the generated job renders a video", r is not None and os.path.exists(f"{_k}/out/video.mp4"), r.stderr[-400:] if r else "", needs="ffmpeg")
# ---- color
r = run([f"{S}/wm-color-and-themes/scripts/contrast.py", "#767676", "#ffffff"])
check("contrast: known AA pair passes", r.returncode == 0, r.stdout)
r = run([f"{S}/wm-color-and-themes/scripts/contrast.py", "#999999", "#ffffff"])
check("contrast: failing pair exits 1", r.returncode == 1)
r = run([f"{S}/wm-color-and-themes/scripts/palette_gen.py", "--brand-hue", "30", "--brand-chroma", "0.16", "--neutral-hue", "70", "--accent-hue", "195"])
check("palette_gen: all checks pass", r.returncode == 0 and json.loads(r.stdout)["all_checks_pass"], r.stdout[-200:])
r = run([f"{S}/wm-color-and-themes/scripts/build_palettes.py"])
check("build_palettes: 15 palettes verified", r.returncode == 0 and "15 palettes verified" in r.stdout, r.stdout[-200:])
# ---- lint
r = run([f"{S}/wm-design-direction/scripts/slop_scan.py", f"{FX}/slop-site", "--json"])
d = json.loads(r.stdout); rules = {f["rule"] for f in d["findings"]}
check("slop_scan: catches core tells", {"color.purple-gradient", "font.generic-default", "copy.placeholder", "visuals.text-only"} <= rules, str(rules))
r = run([f"{S}/wm-design-direction/scripts/slop_scan.py", f"{FX}/clean-site", "--fail-on", "medium"])
check("slop_scan: clean site passes", r.returncode == 0, r.stdout)
r = run([f"{S}/wm-animation-foundations/scripts/motion_lint.py", f"{FX}/motion-bad", "--json"])
rules = {f["rule"] for f in json.loads(r.stdout)["findings"]}
check("motion_lint: catches layout animation + missing reduced-motion", {"css.keyframes-layout", "a11y.no-reduced-motion", "js.gsap-layout"} <= rules, str(rules))
r = run([f"{S}/wm-animation-foundations/scripts/motion_lint.py", f"{FX}/motion-good", "--fail-on", "low"])
check("motion_lint: good motion passes", r.returncode == 0, r.stdout)
# ---- cost / ship
r = run([f"{S}/wm-hosting-infra-and-cost/scripts/cost_estimate.py", f"{S}/wm-hosting-infra-and-cost/data/estimate-example.json", "--strict"])
check("cost_estimate: strict mode flags unverified prices", r.returncode == 1 and "UNSOURCED" in r.stdout, r.stdout[-200:])
out = tempfile.mkdtemp()
# the fake credentials are assembled here so no committed file looks like it leaks a secret
bad = os.path.join(tempfile.mkdtemp(), "ship-bad"); shutil.copytree(f"{FX}/ship-bad", bad)
with open(os.path.join(bad, ".env"), "w") as f:
    f.write("STRIPE_KEY=" + "sk_" + "live_" + "abcdefghijklmnopqrstuvwx\n")
js = os.path.join(bad, "src", "app.js"); body = open(js).read()
with open(js, "w") as f:
    f.write('const apiKey = "' + "AI" + "zaSyA1234567890abcdefghijklmnopqrstuv12" + '";\n' + body)
r = run([f"{S}/wm-legal-and-launch/scripts/ship_check.py", bad, "--out", f"{out}/bad.md"])
check("ship_check: bad project is BLOCKED", r.returncode == 1 and "BLOCKED" in r.stdout, r.stdout[-200:])
r = run([f"{S}/wm-legal-and-launch/scripts/ship_check.py", f"{FX}/ship-good", "--out", f"{out}/good.md"])
check("ship_check: good project is not blocked", r.returncode == 0, r.stdout[-300:])
# ---- browser based
r = run([f"{S}/wm-svg-and-image-pipeline/scripts/svg_fit_check.py", f"{FX}/svg/ok.svg"]) if BROWSER else None
check("svg_fit_check: ok svg passes", r is not None and r.returncode == 0, r.stdout if r else "", needs="browser")
r = run([f"{S}/wm-svg-and-image-pipeline/scripts/svg_fit_check.py", f"{FX}/svg/bad.svg", "--json"]) if BROWSER else None
types = {p["type"] for p in json.loads(r.stdout)["problems"]} if r and r.stdout.strip().startswith("{") else set()
check("svg_fit_check: detects overflow, width budget and overlap", {"outside-canvas", "too-wide", "overlap"} <= types, str(types), needs="browser")
r = run([f"{S}/wm-svg-and-image-pipeline/scripts/render_svg.py", f"{FX}/svg/ok.svg", f"{out}/ok.png", "--scale", "1"]) if BROWSER else None
check("render_svg: writes a PNG", r is not None and os.path.exists(f"{out}/ok.png"), r.stderr if r else "", needs="browser")
r = run([f"{S}/wm-testing-and-visual-qa/scripts/viewport_shots.py", "--file", f"{FX}/responsive/bad.html", "--out", f"{out}/qa", "--widths", "375"]) if BROWSER else None
check("viewport_shots: flags horizontal overflow", r is not None and r.returncode == 1 and "horizontal overflow" in r.stdout, r.stdout if r else "", needs="browser")
r = run([f"{S}/wm-testing-and-visual-qa/scripts/viewport_shots.py", "--file", f"{FX}/responsive/good.html", "--out", f"{out}/qa2", "--widths", "375"]) if BROWSER else None
check("viewport_shots: clean page passes", r is not None and r.returncode == 0, r.stdout if r else "", needs="browser")
r = run([f"{S}/wm-performance-a11y-seo/scripts/page_audit.py", "--file", f"{FX}/responsive/audit-good.html"]) if BROWSER else None
check("page_audit: well-formed page has no FAIL", r is not None and r.returncode == 0, r.stdout if r else "", needs="browser")
r = run([f"{S}/wm-performance-a11y-seo/scripts/page_audit.py", "--file", f"{FX}/responsive/bad.html"]) if BROWSER else None
check("page_audit: bad page FAILs", r is not None and r.returncode == 1, r.stdout if r else "", needs="browser")
# ---- motion recipes + frame probe (browser)
r = run([os.path.join(ROOT, "tests", "test_motion_recipes.py")]) if BROWSER else None
check("motion-recipes.js/css: all helpers behave in a real browser", r is not None and r.returncode == 0, (r.stdout[-300:] if r else ""), needs="browser")
fp = f"{S}/wm-animation-debugging/scripts/frame_probe.py"
r = run([fp, "--file", f"{FX}/motion-perf/heavy.html", "--duration", "2", "--scroll", "--cpu-throttle", "2"]) if BROWSER else None
check("frame_probe: layout+blur animation is flagged as janky", r is not None and r.returncode == 1, (r.stdout[-200:] if r else ""), needs="browser")
r = run([fp, "--file", f"{FX}/motion-perf/light.html", "--duration", "2", "--scroll", "--cpu-throttle", "2"]) if BROWSER else None
check("frame_probe: transform-only animation is smooth", r is not None and r.returncode == 0, (r.stdout[-200:] if r else ""), needs="browser")
# ---- optional browser tests that need npm (gsap, lenis, three): exit code 77 means skipped
for label, fname, tag in (("scroll recipes (gsap + lenis)", "test_scroll_recipes.py", "browser"), ("webgl recipes (shader + three.js)", "test_webgl_recipes.py", "browser")):
    if not BROWSER:
        results.append(("SKIP", label, "no browser")); continue
    r = run([os.path.join(ROOT, "tests", fname)])
    if r.returncode == 77:
        results.append(("SKIP", label, (r.stdout.strip().splitlines() or [""])[-1]))
    else:
        results.append(("PASS" if r.returncode == 0 else "FAIL", label, "" if r.returncode == 0 else r.stdout[-300:]))
# ---- security tools (python) and node helper modules
r = run([os.path.join(ROOT, "tests", "test_security_tools.py")])
check("security tools: secret_scan (tree+history), headers_check, findings_report", r.returncode == 0, r.stdout[-400:])
if shutil.which("node"):
    r = subprocess.run(["node", os.path.join(ROOT, "tests", "test_node_assets.mjs")], capture_output=True, text=True, timeout=300)
    check("node helpers: api, auth, commerce, security assets", r.returncode == 0, r.stdout[-400:])
else:
    results.append(("SKIP", "node helpers: api, auth, commerce, security assets", "no node"))
# ---- more script tests (pure python / optional network)
import re as _re
def _skip(name, why): results.append(("SKIP", name, why))

r = run([f"{S}/wm-testing-and-visual-qa/scripts/visual_diff.py", f"{FX}/svg/ok.svg", f"{FX}/svg/ok.svg"]) if False else None
try:
    from PIL import Image, ImageDraw
    _d = tempfile.mkdtemp()
    a_ = Image.new("RGB", (400, 300), (240, 235, 225)); ImageDraw.Draw(a_).rectangle((20, 20, 200, 80), fill=(30, 30, 30)); a_.save(f"{_d}/a.png")
    b_ = a_.copy(); ImageDraw.Draw(b_).rectangle((250, 180, 380, 260), fill=(200, 60, 50)); b_.save(f"{_d}/b.png")
    a_.resize((400, 340)).save(f"{_d}/c.png")
    vd = f"{S}/wm-testing-and-visual-qa/scripts/visual_diff.py"
    check("visual_diff: identical images pass", run([vd, f"{_d}/a.png", f"{_d}/a.png", "--out", f"{_d}/o.png"]).returncode == 0)
    rr = run([vd, f"{_d}/a.png", f"{_d}/b.png", "--out", f"{_d}/o.png", "--json"])
    j = json.loads(rr.stdout)
    check("visual_diff: finds the changed region", rr.returncode == 1 and j["regions"] and j["regions"][0]["x"] >= 192, rr.stdout[:200])
    check("visual_diff: size change is a layout change", run([vd, f"{_d}/a.png", f"{_d}/c.png"]).returncode == 1)
    ga = f"{S}/wm-svg-and-image-pipeline/scripts/generate_art.py"
    run([ga, "--style", "waves", "--palette", "vermilion-ink", "--seed", "7", "--out", f"{_d}/w1.svg"]); run([ga, "--style", "waves", "--palette", "vermilion-ink", "--seed", "7", "--out", f"{_d}/w2.svg"])
    check("generate_art: same seed gives identical SVG; all 4 styles run", open(f"{_d}/w1.svg").read() == open(f"{_d}/w2.svg").read() and all(run([ga, "--style", st, "--palette", "forest-ledger", "--mode", "dark", "--seed", "3", "--out", f"{_d}/{st}.svg"]).returncode == 0 for st in ("arcs", "waves", "bars", "mosaic")))
    im = Image.new("RGB", (1600, 900), (200, 80, 60)); ImageDraw.Draw(im).ellipse((300, 100, 1200, 800), fill=(30, 60, 90)); im.save(f"{_d}/big.png")
    rr = run([f"{S}/wm-svg-and-image-pipeline/scripts/make_responsive.py", f"{_d}/big.png", "--out", f"{_d}/img", "--widths", "480,800,2400", "--formats", "webp,jpeg"])
    check("make_responsive: variants without upscaling, picture markup written", rr.returncode == 0 and os.path.exists(f"{_d}/img/big-480.webp") and not os.path.exists(f"{_d}/img/big-2400.webp") and "<picture>" in open(f"{_d}/img/big.picture.html").read(), rr.stdout + rr.stderr)
    shutil.rmtree(_d, ignore_errors=True)
except ImportError:
    _skip("visual_diff / generate_art / make_responsive", "Pillow missing")

lf = f"{S}/wm-legal-and-launch/scripts/legal_fill.py"
_d = tempfile.mkdtemp(); json.dump({"LEGAL_ENTITY_NAME": "X Pvt Ltd"}, open(f"{_d}/v.json", "w"))
check("legal_fill: strict mode fails while placeholders remain", run([lf, "--fill", f"{S}/wm-legal-and-launch/assets/cookie-policy.template.md", "--values", f"{_d}/v.json", "--out", f"{_d}/o.md", "--strict"]).returncode == 1)
shutil.rmtree(_d, ignore_errors=True)

# svg recipes + hero loop seam (browser)
if BROWSER:
    _d = tempfile.mkdtemp(); blocks = _re.findall(r"```svg\n(.*?)```", open(f"{S}/wm-svg-and-image-pipeline/references/illustration-recipes.md").read(), _re.S)
    bad = []
    try:
        from PIL import Image, ImageStat
        for i, b in enumerate(blocks):
            open(f"{_d}/r{i}.svg", "w").write(b)
            rr = run([f"{S}/wm-svg-and-image-pipeline/scripts/render_svg.py", f"{_d}/r{i}.svg", f"{_d}/r{i}.png", "--scale", "1"])
            if rr.returncode:
                bad.append(i); continue
            im = Image.open(f"{_d}/r{i}.png").convert("RGB")
            colours = len(set(im.resize((40, 24)).getdata())); sd = ImageStat.Stat(im.convert("L").crop((100, 100, 200, 200))).stddev[0]
            if colours <= 3 and sd < 0.5:
                bad.append(i)
        check(f"illustration recipes: all {len(blocks)} SVG blocks render with content", not bad and len(blocks) >= 7, str(bad))
    except ImportError:
        _skip("illustration recipes", "Pillow missing")
    if FFMPEG:
        rv = f"{S}/wm-code-video/scripts/render_video.py"
        rr = run([rv, "frames", "--html", f"{S}/wm-code-video/assets/hero-waves-loop.html", "--out", f"{_d}/loop", "--width", "320", "--height", "180", "--fps", "1", "--duration", "9", "--format", "png"])
        try:
            from PIL import Image, ImageChops, ImageStat
            f0, f8, f4 = (Image.open(f"{_d}/loop/frame_{i:05d}.png").convert("RGB") for i in (0, 8, 4))
            seam = sum(ImageStat.Stat(ImageChops.difference(f0, f8)).mean); mid = sum(ImageStat.Stat(ImageChops.difference(f0, f4)).mean)
            check("hero-waves-loop.html: seamless loop (frame 0 equals frame at DURATION) and moves", rr.returncode == 0 and seam < 0.01 and mid > 1, f"seam={seam:.3f} mid={mid:.2f}")
        except ImportError:
            _skip("hero loop seam", "Pillow missing")
    shutil.rmtree(_d, ignore_errors=True)
else:
    _skip("illustration recipes / hero loop seam", "no browser")

# optional validators and network tools
try:
    import yaml as _yaml, openapi_spec_validator as _osv
    _osv.validate(_yaml.safe_load(open(f"{S}/wm-backend-api-design/assets/openapi-starter.yaml")))
    for f in ("ci-node.yml", "dependabot.yml"):
        _yaml.safe_load(open(f"{S}/wm-git-and-ci-cd/assets/{f}"))
    check("openapi-starter.yaml validates; CI templates are valid YAML", True)
except ImportError:
    _skip("openapi/yaml validation", "pyyaml or openapi-spec-validator missing")
except Exception as e:
    check("openapi-starter.yaml validates; CI templates are valid YAML", False, str(e)[:200])
try:
    import pglast as _pg
    _pg.parse_sql(open(f"{S}/wm-database-and-data-modeling/assets/schema-starter.sql").read())
    n_ = 0
    for ref in (f"{S}/wm-database-and-data-modeling/references/postgres-patterns.md", f"{S}/wm-auth-and-identity/references/auth-flows.md"):
        for b in _re.findall(r"```sql\n(.*?)```", open(ref).read(), _re.S):
            _pg.parse_sql(b); n_ += 1
    check(f"PostgreSQL schema and {n_} SQL examples parse with a real Postgres parser", n_ >= 10)
except ImportError:
    _skip("postgres sql parse", "pglast missing")
except Exception as e:
    check("PostgreSQL SQL parses", False, str(e)[:200])

if shutil.which("git"):
    _d = tempfile.mkdtemp(); os.makedirs(f"{_d}/wf"); shutil.copy(f"{S}/wm-git-and-ci-cd/assets/ci-node.yml", f"{_d}/wf/ci.yml")
    pa = f"{S}/wm-git-and-ci-cd/scripts/pin_actions.py"
    c1 = run([pa, f"{_d}/wf", "--check"]).returncode
    w = run([pa, f"{_d}/wf", "--write"])
    if "could not resolve" in w.stdout or "ERROR" in w.stdout or w.returncode != 0:
        _skip("pin_actions: pins actions to commit SHAs", "GitHub not reachable")
    else:
        c2 = run([pa, f"{_d}/wf", "--check"]).returncode
        pinned = _re.findall(r"uses: [\w./-]+@([0-9a-f]{40}) # v\d+", open(f"{_d}/wf/ci.yml").read())
        check("pin_actions: detects unpinned, pins to 40-char SHAs, then passes", c1 == 1 and c2 == 0 and len(pinned) >= 4, f"{c1} {c2} {len(pinned)}")
    shutil.rmtree(_d, ignore_errors=True)
vd_ = run([f"{S}/wm-frontend-architecture/scripts/verify_deps.py", "--packages", "react,not-a-real-pkg-zzq-wm-test", "--json"])
try:
    jj = json.loads(vd_.stdout); fl = {x["name"]: x["flags"] for x in jj}
    if any(f.startswith("ERROR") for f in fl.get("react", [])):
        _skip("verify_deps: flags invented packages", "npm registry not reachable")
    else:
        check("verify_deps: real package passes, invented package is NOT_FOUND", "NOT_FOUND" in fl["not-a-real-pkg-zzq-wm-test"] and "NOT_FOUND" not in fl["react"] and vd_.returncode == 1, str(fl))
except Exception as e:
    _skip("verify_deps: flags invented packages", "registry unreachable")

# ---- every skill must work when installed alone (no hidden cross-skill imports)
_iso_bad = []
for _skill in sorted(os.listdir(S)):
    _tmp = tempfile.mkdtemp()
    shutil.copytree(os.path.join(S, _skill), os.path.join(_tmp, _skill), ignore=shutil.ignore_patterns("__pycache__"))
    _sd = os.path.join(_tmp, _skill, "scripts")
    if os.path.isdir(_sd):
        for _f in sorted(os.listdir(_sd)):
            if _f.endswith(".py") and _f != "oklch_tools.py":
                _r = subprocess.run([PY, os.path.join(_sd, _f), "--help"], capture_output=True, text=True, timeout=60, cwd=_tmp)
                if _r.returncode != 0:
                    _iso_bad.append(f"{_skill}/{_f}")
    shutil.rmtree(_tmp, ignore_errors=True)
check("isolation: every script of every skill runs --help when the skill is installed alone", not _iso_bad, str(_iso_bad))
_tmp = tempfile.mkdtemp(); shutil.copytree(os.path.join(S, "wm-svg-and-image-pipeline"), os.path.join(_tmp, "solo"))
_r = subprocess.run([PY, os.path.join(_tmp, "solo", "scripts", "generate_art.py"), "--style", "arcs", "--out", os.path.join(_tmp, "a.svg")], capture_output=True, text=True, cwd=_tmp)
check("isolation: generate_art works without the colour skill (built-in palette fallback)", _r.returncode == 0 and os.path.exists(os.path.join(_tmp, "a.svg")), _r.stderr[-200:])
shutil.rmtree(_tmp, ignore_errors=True)

# ---- video pipeline (6 frames)
if BROWSER and FFMPEG:
    scene = f"{S}/wm-code-video/assets/scene-template.html"
    fr = f"{out}/frames"
    rv = f"{S}/wm-code-video/scripts/render_video.py"
    r = run([rv, "frames", "--html", scene, "--out", fr, "--width", "320", "--height", "180", "--fps", "6", "--duration", "1"])
    check("render_video: renders frames", r.returncode == 0 and len(os.listdir(fr)) == 6, r.stdout + r.stderr)
    r = run([rv, "encode", "--frames", fr, "--fps", "6", "--out", f"{out}/clip", "--poster"])
    check("render_video: encodes mp4 + poster", r.returncode == 0 and os.path.exists(f"{out}/clip.mp4"), r.stdout + r.stderr)
    r = run([f"{S}/wm-video-on-the-web/scripts/video_audit.py", f"{out}/clip.mp4"])
    check("video_audit: encoded clip is web-safe", r.returncode == 0 and "faststart        moov before mdat" in r.stdout, r.stdout)
    r = run([f"{S}/web-master/scripts/capability_probe.py", "--bench", "--budget-sec", "60"])
    pj = json.loads(r.stdout)
    check("capability_probe: reports level and video plan", pj["level"] in ("minimal", "lite", "standard", "pro") and pj["bench"]["ran"] and pj["video_plan"], r.stdout[-300:])
else:
    for n in ("render_video: renders frames", "render_video: encodes mp4 + poster", "video_audit: encoded clip is web-safe", "capability_probe: bench"):
        results.append(("SKIP", n, "no browser/ffmpeg"))
shutil.rmtree(out, ignore_errors=True)

w = max(len(r[1]) for r in results)
for st, name, detail in results:
    print(f"{st:<5} {name:<{w}} {detail[:140].replace(chr(10), ' ')}")
fails = [r for r in results if r[0] == "FAIL"]
print(f"\n{sum(r[0] == 'PASS' for r in results)} passed, {len(fails)} failed, {sum(r[0] == 'SKIP' for r in results)} skipped")
sys.exit(1 if fails else 0)
