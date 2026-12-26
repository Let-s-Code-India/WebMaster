#!/usr/bin/env python3
"""Static lint for animation performance and safety problems (CSS, JS, TS, JSX, TSX, Vue, Svelte, Astro, HTML).

  python3 motion_lint.py PATH [--json] [--fail-on high|medium|low]

It cannot see runtime behaviour: use it as a fast first filter, then measure (see wm-testing-and-visual-qa).
Standard library only (Python 3.8+).
"""
import argparse
import json
import os
import re
import sys

EXTS = {".css", ".scss", ".sass", ".less", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".vue", ".svelte", ".astro", ".html", ".htm"}
SKIP = {"node_modules", ".git", "dist", "build", ".next", ".nuxt", ".svelte-kit", ".output", "coverage", "vendor", ".turbo", ".cache"}
SEV = {"high": 3, "medium": 2, "low": 1}

LAYOUT_PROPS = r"(?:width|height|min-width|max-width|min-height|max-height|top|left|right|bottom|inset(?:-[a-z]+)*|margin(?:-[a-z]+)?|padding(?:-[a-z]+)?|font-size|line-height|letter-spacing|border(?:-[a-z]+)?-width|flex-basis|gap|grid-template-(?:columns|rows))"
LAYOUT_JS = r"(?:width|height|minWidth|maxWidth|minHeight|maxHeight|top|left|right|bottom|margin\w*|padding\w*|fontSize|lineHeight|letterSpacing|flexBasis|gap)"
PAINT_PROPS = r"(?:box-shadow|filter|backdrop-filter|background-position|background-size|border-radius|clip-path|text-shadow|outline)"
ANIM_SIGNS = re.compile(r"@keyframes|\banimation\s*:|\banimation-name|\btransition\s*:|gsap\.|ScrollTrigger|framer-motion|from ['\"]motion|anime\(|\.animate\(|requestAnimationFrame|lottie", re.I)


def walk(root):
    if os.path.isfile(root):
        yield root
        return
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in SKIP]
        for f in fn:
            if os.path.splitext(f)[1].lower() in EXTS:
                yield os.path.join(dp, f)


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def add(out, rule, sev, rel, line, msg, fix, snippet=""):
    out.append({"rule": rule, "severity": sev, "file": rel, "line": line, "snippet": snippet.strip()[:110], "message": msg, "fix": fix})


def lint_file(path, rel, out, project):
    try:
        text = open(path, encoding="utf-8", errors="ignore").read()
    except Exception:
        return
    ext = os.path.splitext(path)[1].lower()
    if ANIM_SIGNS.search(text):
        project["has_motion"] = True
    if re.search(r"prefers-reduced-motion|matchMedia\([^)]*reduce|useReducedMotion|MotionConfig|reducedMotion", text, re.I):
        project["has_reduced"] = True

    # keyframes: layout / paint properties
    for m in re.finditer(r"@keyframes\s+([\w-]+)\s*\{((?:[^{}]|\{[^{}]*\})*)\}", text):
        name, body = m.group(1), m.group(2)
        props = set(re.findall(r"(?<![\w-])([a-z-]+)\s*:", body))
        lay = sorted(p for p in props if re.fullmatch(LAYOUT_PROPS, p))
        pai = sorted(p for p in props if re.fullmatch(PAINT_PROPS, p))
        if lay:
            add(out, "css.keyframes-layout", "high", rel, line_of(text, m.start()),
                f"@keyframes {name} animates layout properties {lay}: forces layout every frame.",
                "Animate transform (translate/scale) and opacity; use FLIP for size or position changes.")
        if pai:
            add(out, "css.keyframes-paint", "medium", rel, line_of(text, m.start()),
                f"@keyframes {name} animates paint-heavy properties {pai}.",
                "Animate opacity/transform on a pseudo-element or layer instead (e.g. fade a pre-rendered shadow).")
        if re.search(r"blur\(\s*(?:[3-9]\d|\d{3,})px", body):
            add(out, "css.large-blur-anim", "medium", rel, line_of(text, m.start()),
                f"@keyframes {name} animates a large blur.", "Pre-blur once (static) and animate opacity/transform of that layer.")

    # transitions
    for m in re.finditer(r"transition(?:-property)?\s*:\s*([^;}{]+)[;}]", text):
        decl = m.group(1)
        for part in decl.split(","):
            tok = part.strip().split()
            if not tok:
                continue
            prop = tok[0]
            ln = line_of(text, m.start())
            if prop == "all":
                add(out, "css.transition-all", "medium", rel, ln, "transition: all animates every changing property, including layout.",
                    "List properties explicitly (transform, opacity, background-color).", m.group(0))
            elif re.fullmatch(LAYOUT_PROPS, prop):
                add(out, "css.transition-layout", "high", rel, ln, f"Transition on layout property '{prop}'.",
                    "Transition transform/opacity, or use grid-template-rows 0fr-to-1fr for accordion height.", m.group(0))
            elif re.fullmatch(PAINT_PROPS, prop):
                add(out, "css.transition-paint", "low", rel, ln, f"Transition on paint-heavy property '{prop}'.",
                    "Acceptable for small elements; avoid on large areas or lists.", m.group(0))
    for m in re.finditer(r"\btransition-all\b", text):
        add(out, "tw.transition-all", "low", rel, line_of(text, m.start()), "Tailwind transition-all.", "Use transition-colors / transition-transform / transition-opacity.")

    # JS animation libraries touching layout props
    for m in re.finditer(r"(?:gsap|tl|timeline|\w*[tT]ween\w*)\s*\.\s*(?:to|from|fromTo|set)\s*\(([^;]{0,400})", text):
        if re.search(r"[{,\s]" + LAYOUT_JS + r"\s*:", m.group(1)):
            add(out, "js.gsap-layout", "high", rel, line_of(text, m.start()), "GSAP tween animates layout properties.",
                "Use x/y/scale/rotation/autoAlpha; for size changes use Flip plugin or scale with counter-scale.", m.group(0)[:100])
    for m in re.finditer(r"animate\s*=\s*\{\{([^}]{0,300})\}\}", text):
        if re.search(r"(?<![\w])" + LAYOUT_JS + r"\s*:", m.group(1)):
            add(out, "js.motion-layout", "medium", rel, line_of(text, m.start()), "Motion component animates a layout property.",
                "Prefer x/y/scale/opacity; use the layout prop (FLIP) for size/position changes.", m.group(0)[:100])
    for m in re.finditer(r"\.style\.(?:left|top|width|height|margin\w*)\s*=", text):
        add(out, "js.style-layout-write", "medium", rel, line_of(text, m.start()), "Direct write to a layout style property.",
            "Write transform via CSS variables or element.animate(); batch reads before writes.", m.group(0))

    # will-change
    wc = re.findall(r"will-change\s*:\s*([^;}]+)", text)
    if any(w.strip() == "all" for w in wc):
        add(out, "css.will-change-all", "high", rel, 0, "will-change: all is invalid in effect and wasteful.", "Name the property: will-change: transform, only during animation.")
    if len(wc) > 5:
        add(out, "css.will-change-many", "medium", rel, 0, f"{len(wc)} will-change declarations: each can allocate a GPU layer.", "Apply will-change only to elements about to animate; remove afterwards.")

    # listeners
    for m in re.finditer(r"addEventListener\(\s*['\"](scroll|wheel|touchmove|touchstart|mousemove|resize)['\"]\s*,([^;]{0,200})", text):
        if m.group(1) in ("scroll", "wheel", "touchmove", "touchstart") and "passive" not in m.group(2):
            add(out, "js.non-passive-listener", "medium", rel, line_of(text, m.start()), f"'{m.group(1)}' listener without {{ passive: true }}.",
                "Add { passive: true }; throttle with requestAnimationFrame or use IntersectionObserver / scroll-driven animations.", m.group(0)[:90])
    for m in re.finditer(r"\bonscroll\s*=|window\.onscroll", text):
        add(out, "js.onscroll", "low", rel, line_of(text, m.start()), "onscroll assignment.", "Prefer IntersectionObserver, CSS scroll-driven animations or a passive listener.")

    # timers used as animation loops
    for m in re.finditer(r"setInterval\s*\(([^;]{0,240})", text):
        if re.search(r"style|classList|transform|scroll", m.group(1)):
            add(out, "js.setinterval-animation", "medium", rel, line_of(text, m.start()), "setInterval driving visual changes.",
                "Use requestAnimationFrame with delta time, WAAPI, or CSS animations.", m.group(0)[:90])
    if "requestAnimationFrame" in text and "cancelAnimationFrame" not in text and ext in {".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte", ".mjs"}:
        add(out, "js.raf-no-cancel", "low", rel, 0, "requestAnimationFrame used with no cancelAnimationFrame in this file.",
            "Cancel on unmount/visibility change and stop loops when offscreen.")

    # viewport units
    for m in re.finditer(r"(?<![\w-])100vh\b", text):
        add(out, "css.100vh", "low", rel, line_of(text, m.start()), "100vh jumps with mobile browser toolbars.", "Use 100svh (stable) or 100dvh (dynamic) with a vh fallback.")

    # infinite animations
    inf = len(re.findall(r"\binfinite\b|repeat\s*:\s*-1|\bloop\s*:\s*true", text))
    if inf >= 4:
        add(out, "anim.many-infinite", "medium", rel, 0, f"{inf} infinite animations in one file.", "Limit continuous motion; pause offscreen and honour reduced motion.")

    # ScrollTrigger lifecycle in component frameworks
    if ext in {".jsx", ".tsx", ".vue", ".svelte"} and re.search(r"ScrollTrigger|scrollTrigger\s*:", text):
        if not re.search(r"useGSAP|\.revert\(|\.kill\(|gsap\.context|onUnmounted|onDestroy|ctx\.revert", text):
            add(out, "js.scrolltrigger-no-cleanup", "medium", rel, 0, "ScrollTrigger used in a component without cleanup.",
                "Wrap in gsap.context() / useGSAP and revert on unmount; this also fixes React StrictMode double-runs.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--fail-on", choices=["high", "medium", "low"])
    a = ap.parse_args()
    root = a.path
    base = root if os.path.isdir(root) else os.path.dirname(root) or "."
    out, project = [], {"has_motion": False, "has_reduced": False}
    n = 0
    for p in walk(root):
        n += 1
        lint_file(p, os.path.relpath(p, base), out, project)
    if project["has_motion"] and not project["has_reduced"]:
        add(out, "a11y.no-reduced-motion", "high", "(project)", 0, "Animation present but no prefers-reduced-motion handling anywhere.",
            "Add a @media (prefers-reduced-motion: reduce) block (remove parallax/auto-play/large movement, keep opacity fades) and gate JS motion with matchMedia.")
    out.sort(key=lambda f: (-SEV[f["severity"]], f["file"], f["line"]))
    if a.json:
        print(json.dumps({"files": n, "findings": out}, indent=2))
    else:
        print(f"Files scanned: {n} | findings: {len(out)}")
        for f in out:
            loc = f"{f['file']}:{f['line']}" if f["line"] else f["file"]
            print(f"[{f['severity'].upper():6}] {f['rule']:<28} {loc}\n         {f['message']}\n         fix: {f['fix']}")
            if f["snippet"]:
                print(f"         > {f['snippet']}")
        if not out:
            print("No static motion problems found. Still measure frame timing on a real device.")
    if a.fail_on and any(SEV[f["severity"]] >= SEV[a.fail_on] for f in out):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
