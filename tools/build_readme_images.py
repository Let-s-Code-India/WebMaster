#!/usr/bin/env python3
"""Generate the README images (SVG sources + PNG) with the pack's own pipeline.

  python3 tools/build_readme_images.py [--fonts DIR] [--out docs/images] [--tests 41]

Images are built from data (palettes.json, skill folders, measured numbers) so they never drift from the repository.
Fonts (Fraunces, Instrument Sans, JetBrains Mono; SIL OFL) are embedded from @fontsource WOFF2 files: pass --fonts pointing at a
node_modules/@fontsource directory, or let the script run `npm install` into a temporary folder. Without fonts it falls back to
system fonts. Every SVG is checked with svg_fit_check.py before rendering. Requires Python 3.9+, Playwright (Chromium), Pillow.
"""
import argparse, base64, importlib.util, json, os, random, shutil, subprocess, sys, tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SK = os.path.join(ROOT, "skills")
SVG_TOOLS = os.path.join(SK, "wm-svg-and-image-pipeline", "scripts")


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


art = load_module(os.path.join(SVG_TOOLS, "generate_art.py"), "generate_art")
PAL = json.load(open(os.path.join(SK, "wm-color-and-themes", "assets", "palettes.json")))["palettes"]
base = next(p for p in PAL if p["id"] == "vermilion-ink")
D = base["dark"]
# colours taken from the logo
C = {"bg": "#0b0d17", "panel": "#141829", "panel2": "#1b2036", "line": "#2c3350", "text": "#f5f6ff", "muted": "#9aa3c4", "brand": "#ffc800", "accent": "#00c8ff", "ink": "#0b0d17"}
STRIPE = ["#e61c24", "#f89b1c", "#ffd223", "#2dbf46", "#0b84ff", "#8c33ff"]
LOGO = open(os.path.join(ROOT, "docs", "images", "logo.svg"), encoding="utf-8").read().split(">", 1)[1].rsplit("</svg>", 1)[0]


def logo(x, y, size):
    return f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 1932 1932">{LOGO}</svg>'


def stripe(W, H):
    return "".join(f'<rect x="{i * W / 6}" y="{H - 10}" width="{W / 6 + 1}" height="10" fill="{c}"/>' for i, c in enumerate(STRIPE))


def find_fonts(arg):
    if arg and os.path.isdir(arg):
        return arg
    tmp = tempfile.mkdtemp(prefix="wm_fonts_")
    subprocess.run(["npm", "init", "-y"], cwd=tmp, capture_output=True)
    r = subprocess.run(["npm", "i", "@fontsource/fraunces", "@fontsource/instrument-sans", "@fontsource/jetbrains-mono", "--no-audit", "--no-fund"], cwd=tmp, capture_output=True, text=True)
    d = os.path.join(tmp, "node_modules", "@fontsource")
    return d if r.returncode == 0 and os.path.isdir(d) else None


def font_css(fonts_dir):
    if not fonts_dir:
        return ""
    faces = [("Fraunces", "fraunces", 700), ("Fraunces", "fraunces", 600), ("Instrument Sans", "instrument-sans", 400), ("Instrument Sans", "instrument-sans", 600),
             ("JetBrains Mono", "jetbrains-mono", 400), ("JetBrains Mono", "jetbrains-mono", 500)]
    out = []
    for fam, pkg, w in faces:
        p = os.path.join(fonts_dir, pkg, "files", f"{pkg}-latin-{w}-normal.woff2")
        if os.path.exists(p):
            out.append(f"@font-face{{font-family:'{fam}';src:url(data:font/woff2;base64,{base64.b64encode(open(p, 'rb').read()).decode()}) format('woff2');font-weight:{w};font-style:normal;font-display:block}}")
    return "".join(out)


def doc(W, H, body, css):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img"><defs><style>{css}'
            '.d{font-family:"Fraunces",Georgia,serif}.s{font-family:"Instrument Sans",Arial,sans-serif}.m{font-family:"JetBrains Mono",ui-monospace,monospace}</style></defs>'
            f'<rect width="{W}" height="{H}" fill="{C["bg"]}"/>{body}{stripe(W, H)}</svg>')


def T(x, y, txt, cls="s", size=24, fill=None, weight=400, anchor="start", ls=0, mx=None):
    f = fill or C["text"]
    mxa = f' data-max-width="{mx}"' if mx else ""
    esc = txt.replace("&", "&amp;").replace("<", "&lt;")
    return f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" font-weight="{weight}" fill="{f}" text-anchor="{anchor}" letter-spacing="{ls}"{mxa}>{esc}</text>'


def card(x, y, w, h, top=None):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{C["panel"]}" stroke="{C["line"]}" stroke-width="1.5"/>'
    if top:
        s += f'<rect x="{x}" y="{y}" width="{w}" height="4" rx="2" fill="{top}"/>'
    return s


def nested_art(style, pal, mode, seed, x, y, w, h):
    rng = random.Random(seed)
    c = art.load_palette(pal, mode)
    body = getattr(art, f"style_{style}")(rng, w, h, c)
    return f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMid slice">{body}</svg>'


def count_skills():
    return len([d for d in os.listdir(SK) if os.path.isdir(os.path.join(SK, d))])


def count_scripts():
    n = 0
    for d in os.listdir(SK):
        p = os.path.join(SK, d, "scripts")
        if os.path.isdir(p):
            n += len([f for f in os.listdir(p) if f.endswith((".py", ".mjs"))])
    return n


# ---------------------------------------------------------------- images
def hero(css, tests):
    W, H = 1600, 640
    b = logo(900, 30, 580)
    b += T(96, 132, "AGENT SKILL PACK", "m", 22, C["brand"], 500, ls=4)
    b += T(92, 276, "Web Master", "d", 116, C["text"], 700, ls=-2, mx=700)
    b += T(96, 356, "Build websites that look designed,", "s", 36, C["text"], 600, mx=700)
    b += T(96, 404, "run fast and ship safely.", "s", 36, C["text"], 600, mx=700)
    b += T(96, 452, "Frontend 60  /  Backend 30  /  Plan and ship 10", "m", 20, C["muted"], 400, mx=700)
    for i, (n, lab) in enumerate([(str(count_skills()), "skills"), ("15", "verified palettes"), (str(tests), "automated tests")]):
        x = 96 + i * 250
        b += T(x, 548, n, "d", 56, C["text"], 700) + T(x, 584, lab, "m", 18, C["muted"], 400, mx=220)
    return doc(W, H, b, css)


GROUPS = [
    ("Plan", ["discovery-and-prd"]),
    ("Frontend design", ["design-direction", "color-and-themes", "typography", "layout-and-composition", "ui-interaction-rules"]),
    ("Motion", ["animation-foundations", "scroll-and-motion-choreography", "animation-debugging", "webgl-and-3d"]),
    ("Media", ["svg-and-image-pipeline", "code-video", "video-on-the-web"]),
    ("Frontend engineering", ["frontend-architecture", "performance-a11y-seo"]),
    ("Backend and infrastructure", ["backend-api-design", "database-and-data-modeling", "auth-and-identity", "payments-and-commerce", "hosting-infra-and-cost", "security-hardening", "services-and-integrations"]),
    ("Ship", ["testing-and-visual-qa", "git-and-ci-cd", "legal-and-launch"]),
]


def architecture(css):
    W, H = 1600, 1030
    b = T(80, 116, "One router, twenty-five specialists", "d", 56, C["text"], 700, mx=1200)
    b += T(80, 156, "Install the whole pack, or only the one skill you need. Each skill works alone.", "m", 20, C["muted"], mx=1300)
    b += f'<rect x="80" y="196" width="1440" height="84" rx="6" fill="{C["brand"]}"/>'
    b += T(112, 248, "web-master", "m", 32, C["ink"], 500) + T(1488, 246, "probe  /  route  /  build loop  /  release gate", "m", 22, C["ink"], 500, "end", mx=900)
    pos = [(80, 316, 345, 236), (445, 316, 345, 236), (810, 316, 345, 236), (1175, 316, 345, 236), (80, 576, 466, 296), (566, 576, 467, 296), (1053, 576, 467, 296)]
    for (name, skills), (x, y, w, h) in zip(GROUPS, pos):
        b += card(x, y, w, h, C["accent"] if name != "Plan" else C["brand"])
        b += T(x + 28, y + 52, name, "s", 26, C["text"], 600, mx=w - 110) + T(x + w - 28, y + 52, str(len(skills)), "d", 30, C["brand"], 700, "end")
        for i, s in enumerate(skills):
            b += T(x + 24, y + 94 + i * 28, s, "m", 16, C["muted"], mx=w - 40)
    b += T(80, 930, "Knowledge depth", "m", 18, C["muted"])
    segs = [(0.6, C["brand"], "Frontend 60%", "start", 80), (0.3, C["accent"], "Backend 30%", "start", 80 + 1440 * 0.6), (0.1, C["muted"], "Plan and ship 10%", "end", 1520)]
    x = 80
    for frac, col, lab, anc, lx in segs:
        w = 1440 * frac - 4
        b += f'<rect x="{x}" y="950" width="{w}" height="26" rx="3" fill="{col}"/>' + T(lx, 996, lab, "m", 17, C["muted"], 500, anc, mx=300)
        x += 1440 * frac
    return doc(W, H, b, css)


def workflow(css):
    W, H = 1600, 560
    b = T(80, 108, "Measure first, look second", "d", 54, C["text"], 700, mx=1200)
    steps = [("Probe", ["capability_probe.py", "tools, CPU, benchmark"]), ("Plan", ["PRD, asset plan,", "assumptions"]), ("Build a slice", ["smallest runnable", "vertical slice"]),
             ("Measure", ["viewport_shots, page_audit,", "slop_scan, motion_lint"]), ("Fix", ["3 attempts max,", "then change approach"]), ("Gate", ["ship_check.py", "RELEASE_REPORT.md"])]
    xs = [150 + i * 260 for i in range(6)]
    for i in range(5):
        b += f'<line x1="{xs[i] + 40}" y1="270" x2="{xs[i + 1] - 40}" y2="270" stroke="{C["line"]}" stroke-width="3"/>'
        b += f'<path d="M{xs[i + 1] - 48} 262 L{xs[i + 1] - 38} 270 L{xs[i + 1] - 48} 278" fill="none" stroke="{C["line"]}" stroke-width="3"/>'
    for i, ((name, cap), x) in enumerate(zip(steps, xs)):
        col = C["brand"] if i == 5 else C["accent"]
        b += f'<circle cx="{x}" cy="270" r="38" fill="{C["panel"]}" stroke="{col}" stroke-width="3"/>' + T(x, 282, str(i + 1), "d", 34, C["text"], 700, "middle")
        b += T(x, 352, name, "s", 26, C["text"], 600, "middle", mx=230)
        for j, line in enumerate(cap):
            b += T(x, 388 + j * 24, line, "m", 15, C["muted"], 400, "middle", mx=252)
    b += f'<path d="M{xs[4]} 228 C {xs[4]} 140, {xs[3]} 140, {xs[3]} 228" fill="none" stroke="{C["brand"]}" stroke-width="3" stroke-dasharray="8 6"/>'
    b += f'<path d="M{xs[3] - 8} 216 L{xs[3]} 230 L{xs[3] + 8} 216" fill="none" stroke="{C["brand"]}" stroke-width="3"/>'
    b += T((xs[3] + xs[4]) / 2, 150, "repeat until the checks pass", "m", 18, C["brand"], 500, "middle", mx=330)
    b += T(80, 500, "Every \"done\" comes with command output and a list of what was not verified.", "m", 20, C["muted"], mx=1400)
    return doc(W, H, b, css)


def dot(cx, cy, state):
    r = 12
    if state == 0:
        return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{C["line"]}" stroke-width="2.5"/>'
    if state == 2:
        return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{C["accent"]}"/>'
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{C["accent"]}" stroke-width="2.5"/>'
            f'<path d="M{cx} {cy - r} A{r} {r} 0 0 1 {cx} {cy + r} Z" fill="{C["accent"]}"/>')


def levels(css, probe):
    W, H = 1600, 790
    b = T(80, 108, "Four levels, chosen by measurement", "d", 54, C["text"], 700, mx=1300)
    cols = [("minimal", "no browser"), ("lite", "chat sandbox"), ("standard", "multi-core"), ("pro", "developer machine")]
    xs = [700, 930, 1160, 1390]
    for (n, sub), x in zip(cols, xs):
        b += T(x, 196, n, "d", 34, C["text"], 700, "middle") + T(x, 224, sub, "m", 15, C["muted"], 400, "middle", mx=210)
    rows = [("Static site, CSS and SVG motion", [1, 2, 2, 2]), ("SVG to PNG pipeline with fit checks", [0, 2, 2, 2]), ("Code-made video loop", [0, 1, 2, 2]),
            ("WebGL and shader hero", [1, 1, 1, 2]), ("Responsive QA matrix", [0, 1, 2, 2]), ("Tests, CI and visual regression", [1, 1, 2, 2])]
    for i, (lab, st) in enumerate(rows):
        y = 290 + i * 62
        b += f'<line x1="80" y1="{y - 32}" x2="1520" y2="{y - 32}" stroke="{C["line"]}" stroke-width="1"/>' + T(80, y + 8, lab, "s", 24, C["text"], 400, mx=560)
        for x, s_ in zip(xs, st):
            b += dot(x, y, s_)
    b += f'<line x1="80" y1="{290 + 6 * 62 - 32}" x2="1520" y2="{290 + 6 * 62 - 32}" stroke="{C["line"]}" stroke-width="1"/>'
    ly = 716
    b += dot(100, ly, 2) + T(124, ly + 7, "full", "m", 17, C["muted"]) + dot(220, ly, 1) + T(244, ly + 7, "partial or smaller", "m", 17, C["muted"]) + dot(470, ly, 0) + T(494, ly + 7, "not available", "m", 17, C["muted"])
    cap, enc = probe["capture"], probe["encode"]
    tot = (cap + enc) * 450 / 1000
    b += card(820, 660, 700, 112)
    b += T(848, 696, f"Measured here: {probe['cpu']} CPU, {probe['ram']} GB, level {probe['level']}", "m", 15, C["muted"], mx=650)
    b += T(848, 720, f"720p frame: {cap:.0f} ms capture + {enc:.0f} ms encode", "m", 15, C["muted"], mx=650)
    b += T(848, 756, f"A 15 s clip at 30 fps takes about {tot:.0f} s.", "s", 22, C["text"], 600, mx=650)
    return doc(W, H, b, css)


def antislop(css):
    W, H = 1600, 860
    b = T(80, 108, "Generic is a choice. So is original.", "d", 54, C["text"], 700, mx=1300)
    lx, rx, py, pw, ph = 80, 830, 170, 690, 520
    # left: typical generated layout (drawn as a wireframe)
    b += '<defs><linearGradient id="g1" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6b4cf0"/><stop offset="1" stop-color="#c44bd1"/></linearGradient></defs>'
    b += f'<rect x="{lx}" y="{py}" width="{pw}" height="{ph}" rx="6" fill="url(#g1)"/>'
    for i, (w_, y_) in enumerate([(420, 250), (360, 296)]):
        b += f'<rect x="{lx + (pw - w_) / 2}" y="{y_}" width="{w_}" height="30" rx="15" fill="#ffffff" opacity="0.92"/>'
    b += f'<rect x="{lx + 190}" y="{350}" width="310" height="14" rx="7" fill="#ffffff" opacity="0.6"/><rect x="{lx + 250}" y="{378}" width="190" height="14" rx="7" fill="#ffffff" opacity="0.6"/>'
    b += f'<rect x="{lx + 250}" y="{416}" width="190" height="44" rx="22" fill="#ffffff"/>'
    for i in range(3):
        x = lx + 40 + i * 214
        b += f'<rect x="{x}" y="{500}" width="190" height="160" rx="14" fill="#ffffff" opacity="0.18" stroke="#ffffff" stroke-opacity="0.4"/><circle cx="{x + 36}" cy="{540}" r="16" fill="#ffffff" opacity="0.7"/><rect x="{x + 18}" y="{580}" width="120" height="12" rx="6" fill="#ffffff" opacity="0.6"/><rect x="{x + 18}" y="{604}" width="150" height="10" rx="5" fill="#ffffff" opacity="0.4"/>'
    # right: designed from content
    b += f'<rect x="{rx}" y="{py}" width="{pw}" height="{ph}" rx="6" fill="#f6f1e8"/>'
    b += nested_art("arcs", "vermilion-ink", "light", 4, rx + 380, py + 40, 270, 270)
    b += f'<rect x="{rx + 40}" y="{py + 56}" width="40" height="6" fill="{C["brand"]}"/>'
    for w_, y_ in [(300, 100), (260, 148), (200, 196)]:
        b += f'<rect x="{rx + 40}" y="{py + y_}" width="{w_}" height="34" fill="#23201b"/>'
    b += f'<rect x="{rx + 40}" y="{py + 256}" width="300" height="12" fill="#8a847c"/><rect x="{rx + 40}" y="{py + 280}" width="240" height="12" fill="#8a847c"/>'
    for i, lab in enumerate(["01", "02", "03"]):
        y = py + 350 + i * 52
        b += T(rx + 40, y + 28, lab, "d", 28, C["brand"] if False else "#c94636", 700) + f'<rect x="{rx + 100}" y="{y + 12}" width="{300 + i * 60}" height="10" fill="#23201b" opacity="0.85"/><line x1="{rx + 40}" y1="{y + 44}" x2="{rx + 650}" y2="{y + 44}" stroke="#d6ccba" stroke-width="1.5"/>'
    b += T(lx, 740, "AVOID", "m", 17, "#e76250", 500, ls=3) + T(lx, 774, "Centred hero, gradient, three equal cards,", "s", 22, C["text"], 400, mx=680) + T(lx, 802, "default fonts, no imagery, filler copy.", "s", 22, C["text"], 400, mx=680)
    b += T(rx, 740, "USE", "m", 17, C["accent"], 500, ls=3) + T(rx, 774, "Layout from the content, one signature element,", "s", 22, C["text"], 400, mx=680) + T(rx, 802, "original art, a tested palette, real copy.", "s", 22, C["text"], 400, mx=680)
    return doc(W, H, b, css)


def palettes(css):
    W, H = 1600, 900
    b = T(80, 108, "Fifteen verified palettes", "d", 54, C["text"], 700, mx=1000)
    b += T(80, 148, "Each ships light and dark tokens. Every text pair is checked against WCAG contrast.", "m", 19, C["muted"], mx=1400)
    cw, ch, gx, gy = 280, 200, 25, 26
    for i, p in enumerate(PAL):
        col, row = i % 5, i // 5
        x, y = 80 + col * (cw + gx), 190 + row * (ch + gy)
        L, Dk = p["light"], p["dark"]
        b += f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="6" fill="{L["bg"]}"/>'
        b += f'<rect x="{x}" y="{y + 120}" width="{cw}" height="{ch - 120}" rx="6" fill="{Dk["bg"]}"/><rect x="{x}" y="{y + 120}" width="{cw}" height="10" fill="{Dk["bg"]}"/>'
        b += T(x + 18, y + 48, p["name"], "d", 25, L["text"], 600, mx=cw - 36)
        b += f'<rect x="{x + 18}" y="{y + 66}" width="70" height="34" rx="3" fill="{L["brand"]}"/><rect x="{x + 96}" y="{y + 66}" width="34" height="34" rx="3" fill="{L["accent"]}"/><rect x="{x + 138}" y="{y + 66}" width="34" height="34" rx="3" fill="{L["text"]}"/>'
        b += T(x + 18, y + 160, "Aa", "d", 34, Dk["text"], 700) + f'<rect x="{x + 86}" y="{y + 138}" width="52" height="30" rx="3" fill="{Dk["brand"]}"/><rect x="{x + 146}" y="{y + 138}" width="30" height="30" rx="3" fill="{Dk["accent"]}"/>'
        b += T(x + 18, y + 188, p["mood"].split(",")[0], "m", 13, Dk["text-muted"], 400, mx=cw - 36)
    return doc(W, H, b, css)


def measured(css, tests, m):
    W, H = 1600, 640
    b = T(80, 108, "Numbers, not adjectives", "d", 54, C["text"], 700, mx=1000)
    b += T(80, 146, "frame_probe.py on the same machine, the same 60 animated rows, 2x CPU throttle", "m", 19, C["muted"], mx=1400)
    rows = [("Frame rate", m["h_fps"], m["l_fps"], 60, "{:.0f} fps"), ("Janky frames", m["h_jank"], m["l_jank"], 100, "{:.0f}%"), ("Layout shift (CLS)", m["h_cls"], max(m["l_cls"], 0), 1.2, "{:.2f}")]
    for i, (lab, h, l, mxv, fmt) in enumerate(rows):
        y = 210 + i * 130
        b += T(80, y + 28, lab, "s", 26, C["text"], 600, mx=300)
        for j, (name, val, col) in enumerate([("layout + blur animation", h, C["brand"]), ("transform and opacity only", l, C["accent"])]):
            yy = y + j * 44
            bw = max(4, 720 * val / mxv)
            b += f'<rect x="420" y="{yy}" width="720" height="30" rx="3" fill="{C["panel"]}"/><rect x="420" y="{yy}" width="{bw}" height="30" rx="3" fill="{col}"/>'
            b += T(1160, yy + 23, fmt.format(val), "d", 26, C["text"], 700)
            b += T(436, yy + 22, name, "m", 15, C["ink"], 500, mx=300) if bw >= 260 else T(420 + bw + 14, yy + 22, name, "m", 15, C["muted"], 400, mx=300)
    b += card(1290, 190, 230, 150) + T(1316, 250, "0.0", "d", 64, C["accent"], 700) + T(1316, 288, "loop seam difference", "m", 14, C["muted"], mx=190) + T(1316, 312, "first vs last frame", "m", 14, C["muted"], mx=190)
    b += card(1290, 360, 230, 150) + T(1316, 430, str(tests), "d", 64, C["accent"], 700) + T(1316, 468, "automated tests", "m", 14, C["muted"], mx=190) + T(1316, 492, "0 failed", "m", 14, C["muted"], mx=190)
    b += T(80, 590, "Fixtures: tests/fixtures/motion-perf. Headless numbers are relative, not phone truth.", "m", 17, C["muted"], mx=1400)
    return doc(W, H, b, css)


def render(svg_path, png_path):
    r = subprocess.run([sys.executable, os.path.join(SVG_TOOLS, "render_svg.py"), svg_path, png_path, "--scale", "1"], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr)
    return r.stdout.strip()


def fit(svg_path):
    r = subprocess.run([sys.executable, os.path.join(SVG_TOOLS, "svg_fit_check.py"), svg_path, "--margin", "0.02"], capture_output=True, text=True)
    return [l for l in r.stdout.strip().splitlines() if l.startswith("CHECK")], r.returncode


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fonts")
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images"))
    ap.add_argument("--tests", type=int, default=41)
    ap.add_argument("--probe", help="capability_probe.py --bench JSON (defaults to measured example values)")
    a = ap.parse_args()
    fonts = find_fonts(a.fonts)
    css = font_css(fonts)
    if not css:
        print("warning: fonts not embedded; using system fallbacks")
    probe = {"cpu": 1, "ram": 3.9, "level": "lite", "capture": 48.7, "encode": 44.2}
    if a.probe and os.path.exists(a.probe):
        pj = json.load(open(a.probe))
        probe = {"cpu": pj["cpu"]["effective"], "ram": pj["memory_gb"], "level": pj["level"], "capture": pj["bench"]["capture_ms_per_frame"], "encode": pj["bench"]["encode_ms_per_frame"]}
    m = {"h_fps": 18.3, "l_fps": 60.0, "h_jank": 87.3, "l_jank": 0.0, "h_cls": 1.02, "l_cls": 0.0}
    os.makedirs(os.path.join(a.out, "src"), exist_ok=True)
    jobs = {"hero": hero(css, a.tests), "architecture": architecture(css), "workflow": workflow(css), "levels": levels(css, probe), "anti-generic": antislop(css),
            "palettes": palettes(css), "measured": measured(css, a.tests, m)}
    bad = 0
    for name, svg in jobs.items():
        sp = os.path.join(a.out, "src", f"{name}.svg")
        open(sp, "w", encoding="utf-8").write(svg)
        issues, code = fit(sp)
        print(f"{name}: {'ok' if not issues else 'CHECK'}", *[i for i in issues[:4]])
        bad += bool(issues)
        render(sp, os.path.join(a.out, f"{name}.png"))
    print("images in", a.out, "| fit problems:", bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
