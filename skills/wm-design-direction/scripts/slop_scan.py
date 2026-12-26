#!/usr/bin/env python3
"""Scan a web project for generic "AI-built website" tells and for text-only pages.

  python3 slop_scan.py PATH                 # human report
  python3 slop_scan.py PATH --json          # machine-readable
  python3 slop_scan.py PATH --fail-on high  # non-zero exit if a finding of that severity exists

Every finding carries an "instead" hint: a replacement decision, not just a prohibition.
A hit is a prompt to look, not a verdict. Brand guidelines that require the flagged choice win.
Standard library only (Python 3.8+).
"""
import argparse
import colorsys
import json
import os
import re
import sys

MARKUP = {".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte", ".astro", ".mdx"}
STYLE = {".css", ".scss", ".sass", ".less"}
CODE = {".js", ".ts", ".mjs", ".cjs"}
ALL = MARKUP | STYLE | CODE
SKIP = {"node_modules", ".git", "dist", "build", ".next", ".nuxt", ".svelte-kit", ".output", "coverage",
        "vendor", "__pycache__", ".venv", "venv", ".turbo", ".cache"}
VISUAL_FILES = {".png", ".jpg", ".jpeg", ".webp", ".avif", ".svg", ".gif", ".mp4", ".webm", ".mov", ".lottie"}
SEV = {"high": 3, "medium": 2, "low": 1, "info": 0}

EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50\u2705\u2728]")
NOT_X_Y = re.compile(
    r"\b(?:it['’]s|this is|that['’]s|we['’]re|you['’]re|this isn['’]t)\s+not\s+(?:just\s+|only\s+|about\s+)?"
    r"[^.!?\n<>]{2,60}?[,;—–-]\s*(?:it['’]s|it is|but|we['’]re|you['’]re|this is)\b", re.I)
GENERIC_FONT = re.compile(r"(font-family\s*:\s*[^;{}]*?\b(Inter|Geist|Space Grotesk)\b)|"
                          r"(fonts\.googleapis\.com/css2?\?family=(Inter|Geist|Space\+Grotesk))|"
                          r"(from\s+['\"]next/font/google['\"])|(@fontsource[-/a-z]*/(inter|geist|space-grotesk))|"
                          r"(font-(?:sans|display)\s*:\s*\[?\s*['\"](Inter|Geist|Space Grotesk))", re.I)

# (id, severity, regex, extensions, message, instead)
RULES = [
    ("font.generic-default", "medium", GENERIC_FONT, ALL,
     "Inter / Geist / Space Grotesk used as a font. Fine only with a stated reason.",
     "Pick a pairing from product personality (see the font pairings in the wm-typography skill)."),
    ("color.purple-gradient", "high",
     re.compile(r"\b(?:from|via|to)-(?:purple|violet|indigo|fuchsia)-\d{2,3}\b"), MARKUP | CODE,
     "Purple/indigo gradient utility classes: the most common AI colour default.",
     "Use a generated palette with one brand hue (wm-color-and-themes palette_gen.py) and flat fills."),
    ("color.tailwind-indigo-default", "medium",
     re.compile(r"\b(?:bg|text|border|ring|fill|stroke)-(?:indigo|violet|purple)-[4-6]00\b"), MARKUP | CODE,
     "Tailwind indigo/violet 400-600 as brand colour looks like every generated site.",
     "Define brand tokens from a tested palette; do not use framework defaults as identity."),
    ("effect.glass", "medium", re.compile(r"backdrop-filter\s*:|backdrop-blur|-webkit-backdrop-filter", re.I),
     ALL, "Glass / backdrop blur surface.",
     "Use solid tinted surfaces and a 1px border; reserve blur for a single overlay with a functional reason."),
    ("effect.heavy-shadow", "low", re.compile(r"\bshadow-(?:2xl|xl)\b|box-shadow\s*:[^;]*\b(?:[4-9]\d|1\d\d)px"), ALL,
     "Large soft drop shadow.", "Separate surfaces with tone and a hairline border; use one small shadow token at most."),
    ("effect.orb-blob", "medium", re.compile(r"\bblur-(?:2xl|3xl)\b|filter\s*:\s*blur\(\s*(?:[6-9]\d|\d{3})px"), ALL,
     "Large blurred orb/blob background.", "Use a real image, an SVG pattern with intent, or plain colour."),
    ("effect.dot-grid", "low", re.compile(r"radial-gradient\([^)]*\)[^\n]*background-size|bg-\[radial-gradient"), STYLE | MARKUP,
     "Dot-grid background texture.", "Drop it or replace with a purposeful pattern tied to the brand."),
    ("icons.lucide-default", "low", re.compile(r"from\s+['\"]lucide(?:-react|-vue|-svelte|-solid)?['\"]|lucide-react"), CODE | MARKUP,
     "Lucide icons as the default icon set.", "Choose one deliberate icon family or draw a small custom set on one grid."),
    ("icons.sparkles", "medium", re.compile(r"\bSparkles?\b|✨"), MARKUP | CODE,
     "Sparkle icon/emoji (the 'AI feature' cliché).", "Name the feature plainly; use an icon that describes the action."),
    ("icons.emoji-ui", "medium", EMOJI, MARKUP,
     "Emoji used as interface or content decoration.", "Use real iconography or imagery; keep emoji for user-generated content."),
    ("motion.generic-hover", "low", re.compile(r"hover:(?:scale-1\d\d|-translate-y-\d)|group-hover:translate-x-"), MARKUP | CODE,
     "Generic lift/scale/arrow-slide hover.", "Design one hover behaviour per component role and justify it (state change, affordance)."),
    ("motion.transition-all", "low", re.compile(r"\btransition-all\b|transition\s*:\s*all\b"), ALL,
     "transition: all animates unintended properties.", "List the exact properties (transform, opacity, background-color)."),
    ("layout.left-stripe", "low", re.compile(r"\bborder-l-4\b|border-left\s*:\s*[3-8]px\s+solid"), ALL,
     "Coloured left-border stripe on cards/callouts.", "Use a tinted background or a leading icon with real meaning."),
    ("layout.fake-terminal", "medium", re.compile(r"#ff5f56|#ffbd2e|#27c93f|#ff5f57", re.I), ALL,
     "Fake macOS terminal window dots.", "Show a real product screenshot slot or omit."),
    ("layout.bento", "info", re.compile(r"\bbento\b", re.I), ALL,
     "Bento grid.", "Choose layout from content hierarchy; use bento only when tiles truly differ in importance."),
    ("copy.not-x-its-y", "medium", NOT_X_Y, MARKUP | {".md", ".mdx"},
     "'It's not X, it's Y' contrast construction.", "State the claim directly, with a concrete detail."),
    ("copy.placeholder", "high", re.compile(r"lorem ipsum|\bJohn Doe\b|\bJane Doe\b|\bAcme\b|your (?:company|product) name|example@example", re.I),
     MARKUP | {".md", ".mdx"}, "Placeholder or invented copy.",
     "Use real content, or an explicit slot such as [[REAL: customer quote + name + permission]]."),
    ("copy.testimonial-check", "low", re.compile(r"testimonial", re.I), MARKUP,
     "Testimonial section: confirm every quote is real and permitted.", "Remove or replace with a clearly marked empty slot."),
    ("layout.three-up", "info", re.compile(r"grid-cols-3\b|repeat\(\s*3\s*,\s*1fr\s*\)"), MARKUP | STYLE | CODE,
     "Three equal columns.", "Check the content really has three equal-weight items; otherwise vary scale and span."),
]

HEX = re.compile(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")


def hue_sat(hexs):
    h = hexs.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    hh, ll, ss = colorsys.rgb_to_hls(r, g, b)
    return hh * 360, ss, ll


def walk(root):
    if os.path.isfile(root):
        yield root
        return
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in SKIP]
        for f in fn:
            yield os.path.join(dp, f)


def scan(root):
    findings, stats = [], {"files": 0, "visual_refs": 0, "visual_files": 0, "sections": 0, "pages": 0,
                           "has_fetch": False, "has_loading": False, "mentions_privacy": False, "mentions_terms": False,
                           "three_up": 0}
    for path in walk(root):
        ext = os.path.splitext(path)[1].lower()
        rel = os.path.relpath(path, root) if os.path.isdir(root) else os.path.basename(path)
        if ext in VISUAL_FILES:
            stats["visual_files"] += 1
        if ext not in ALL | {".md"}:
            continue
        try:
            text = open(path, encoding="utf-8", errors="ignore").read()
        except Exception:
            continue
        stats["files"] += 1
        low = text.lower()
        lines = text.splitlines()
        if ext in MARKUP:
            stats["pages"] += 1
            stats["sections"] += len(re.findall(r"<section\b|<h2\b", low))
            stats["visual_refs"] += len(re.findall(r"<img\b|<picture\b|<video\b|<svg\b|<canvas\b|<image\b|background-image|<source\b", low))
        if ext in STYLE:
            stats["visual_refs"] += len(re.findall(r"url\(", low))
        if re.search(r"\bfetch\(|axios|usequery|useswr|\$fetch", low):
            stats["has_fetch"] = True
        if re.search(r"skeleton|aria-busy|suspense|isloading|loading\b", low):
            stats["has_loading"] = True
        if "privacy" in low or "privacy" in rel.lower():
            stats["mentions_privacy"] = True
        if "terms" in low or "terms" in rel.lower() or "tos" in rel.lower():
            stats["mentions_terms"] = True
        for rid, sev, rx, exts, msg, instead in RULES:
            if ext not in exts:
                continue
            for i, line in enumerate(lines, 1):
                if rx.search(line):
                    if rid == "layout.three-up":
                        stats["three_up"] += 1
                        continue
                    findings.append({"rule": rid, "severity": sev, "file": rel, "line": i,
                                     "snippet": line.strip()[:120], "message": msg, "instead": instead})
        # gradients using violet/purple/pink hex colours
        for i, line in enumerate(lines, 1):
            if "gradient(" in line:
                bad = []
                for m in HEX.finditer(line):
                    hue, sat, lig = hue_sat(m.group(0))
                    if 255 <= hue <= 330 and sat > 0.35 and 0.2 < lig < 0.8:
                        bad.append(m.group(0))
                if bad:
                    findings.append({"rule": "color.purple-gradient", "severity": "high", "file": rel, "line": i,
                                     "snippet": line.strip()[:120], "message": f"Gradient with violet/purple colours {bad[:3]}.",
                                     "instead": "One brand hue, flat or very subtle tonal shift; verify with palette_gen.py."})
        if ext in MARKUP | {".md", ".mdx"}:
            n = text.count("—")
            if n >= 4:
                findings.append({"rule": "copy.em-dash", "severity": "low", "file": rel, "line": 0, "snippet": f"{n} em dashes",
                                 "message": "Heavy em-dash use is a strong AI-text tell.", "instead": "Use commas, periods or parentheses; keep at most one or two."})
        if ext in STYLE | MARKUP:
            bg = re.search(r"(?:body|html|:root)\s*\{[^}]*background(?:-color)?\s*:\s*(#fff(?:fff)?\b|white\b|#000(?:000)?\b|black\b)", text, re.I | re.S)
            if bg:
                findings.append({"rule": "color.pure-bw-background", "severity": "medium", "file": rel, "line": 0,
                                 "snippet": bg.group(1), "message": "Pure white/black page background.",
                                 "instead": "Use a tinted neutral (e.g. warm off-white or charcoal) from the palette."})
    # project-level
    if stats["pages"] >= 1:
        visuals = stats["visual_refs"] + stats["visual_files"]
        if visuals < 3 and stats["sections"] >= 3:
            findings.append({"rule": "visuals.text-only", "severity": "high", "file": "(project)", "line": 0,
                             "snippet": f"{visuals} visual assets/refs across {stats['sections']} sections",
                             "message": "Text-only site: almost no imagery, illustration, video or generated graphics.",
                             "instead": "Create an asset plan: one visual idea per section (SVG illustration, rendered PNG, code-made video, real photo slot). See wm-svg-and-image-pipeline."})
        if stats["has_fetch"] and not stats["has_loading"]:
            findings.append({"rule": "states.no-loading", "severity": "medium", "file": "(project)", "line": 0, "snippet": "",
                             "message": "Async data is fetched but no loading/skeleton state was found.",
                             "instead": "Add skeletons sized like the final content and aria-busy; add error and empty states too."})
        if not stats["mentions_privacy"] or not stats["mentions_terms"]:
            findings.append({"rule": "legal.missing-pages", "severity": "medium", "file": "(project)", "line": 0, "snippet": "",
                             "message": "Privacy Policy and/or Terms of Service not found.",
                             "instead": "Add pages with clearly marked placeholders (see wm-legal-and-launch templates)."})
        if stats["three_up"] >= 3:
            findings.append({"rule": "layout.three-up", "severity": "info", "file": "(project)", "line": 0,
                             "snippet": f"{stats['three_up']} three-column grids",
                             "message": "Repeated three-equal-column grids.", "instead": "Vary composition between sections."})
    return findings, stats


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--fail-on", choices=["high", "medium", "low"], help="exit 1 if any finding at or above this severity")
    a = ap.parse_args()
    findings, stats = scan(a.path)
    findings.sort(key=lambda f: (-SEV[f["severity"]], f["file"], f["line"]))
    score = sum({"high": 5, "medium": 2, "low": 1, "info": 0}[f["severity"]] for f in findings)
    if a.json:
        print(json.dumps({"tell_score": score, "stats": stats, "findings": findings}, indent=2))
    else:
        print(f"Files scanned: {stats['files']} | pages: {stats['pages']} | visual refs: {stats['visual_refs']} | visual files: {stats['visual_files']}")
        print(f"AI-tell score: {score} (lower is better; 0 means nothing obvious found)\n")
        for f in findings:
            loc = f"{f['file']}:{f['line']}" if f["line"] else f["file"]
            print(f"[{f['severity'].upper():6}] {f['rule']:<28} {loc}")
            print(f"         {f['message']}")
            if f["snippet"]:
                print(f"         > {f['snippet']}")
            print(f"         instead: {f['instead']}")
        if not findings:
            print("No generic-AI tells found.")
    if a.fail_on:
        limit = SEV[a.fail_on]
        if any(SEV[f["severity"]] >= limit for f in findings):
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
