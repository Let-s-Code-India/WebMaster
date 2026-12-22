#!/usr/bin/env python3
"""Render an SVG to PNG (or WebP/JPEG) with a real browser so fonts, filters and masks match what users see.

  python3 render_svg.py in.svg out.png [--scale 2] [--bg "#f6f1e8"] [--format png|webp|jpeg] [--quality 90]

Embed fonts inside the SVG (@font-face with base64 WOFF2) or install them system-wide; otherwise the browser
substitutes a fallback and text metrics change. Transparent background unless --bg is given.
Requires: playwright (python) with Chromium.
"""
import argparse, os, re, sys


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("svg")
    ap.add_argument("out")
    ap.add_argument("--scale", type=float, default=2.0)
    ap.add_argument("--bg")
    ap.add_argument("--format", choices=["png", "webp", "jpeg"])
    ap.add_argument("--quality", type=int, default=90)
    a = ap.parse_args()
    from playwright.sync_api import sync_playwright
    svg = open(a.svg, encoding="utf-8").read()
    m = re.search(r'viewBox\s*=\s*"([\d.\-\s,]+)"', svg)
    if m:
        vb = [float(x) for x in re.split(r"[\s,]+", m.group(1).strip())]
        w, h = vb[2], vb[3]
    else:
        wm = re.search(r'\bwidth\s*=\s*"([\d.]+)', svg)
        hm = re.search(r'\bheight\s*=\s*"([\d.]+)', svg)
        if not (wm and hm):
            sys.exit("SVG needs a viewBox or width/height")
        w, h = float(wm.group(1)), float(hm.group(1))
    fmt = a.format or os.path.splitext(a.out)[1].lstrip(".").lower().replace("jpg", "jpeg") or "png"
    html = f"<!doctype html><meta charset=utf-8><style>html,body{{margin:0;padding:0;background:{a.bg or 'transparent'}}}svg{{display:block;width:{w}px;height:{h}px}}</style>{svg}"
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": int(w), "height": int(h)}, device_scale_factor=a.scale)
        pg.set_content(html)
        pg.evaluate("document.fonts && document.fonts.ready")
        pg.wait_for_timeout(150)
        kw = {"path": a.out, "clip": {"x": 0, "y": 0, "width": w, "height": h}}
        if fmt == "png":
            kw.update(type="png", omit_background=not a.bg)
        elif fmt == "jpeg":
            kw.update(type="jpeg", quality=a.quality)
        else:  # webp: render png then convert with Pillow
            kw.update(path=a.out + ".tmp.png", type="png", omit_background=not a.bg)
        pg.screenshot(**kw)
        b.close()
    if fmt == "webp":
        from PIL import Image
        Image.open(a.out + ".tmp.png").save(a.out, "WEBP", quality=a.quality)
        os.remove(a.out + ".tmp.png")
    print(f"{a.out}: {int(w * a.scale)}x{int(h * a.scale)}px, {os.path.getsize(a.out) / 1024:.0f} KB")


if __name__ == "__main__":
    sys.exit(main())
