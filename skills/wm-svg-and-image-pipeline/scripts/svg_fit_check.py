#!/usr/bin/env python3
"""Measure text in an SVG inside a real browser and report overflow, margin violations and overlaps.

  python3 svg_fit_check.py poster.svg [--margin 0.04] [--json]

Checks (per <text>): inside the viewBox with a safe margin; no overlap with other text boxes;
optional width budget via data-max-width="640" on the <text>. Replaces eyeballing screenshots:
only look at an image when this script prints CHECK lines.
Exit code 1 if any problem is found. Requires: playwright (python) with Chromium.
"""
import argparse, json, re, sys

JS = r"""
(margin) => {
  const svg = document.querySelector('svg');
  const vb = svg.viewBox.baseVal;
  const W = vb.width || svg.getBoundingClientRect().width, H = vb.height || svg.getBoundingClientRect().height;
  const sr = svg.getBoundingClientRect();
  const sx = sr.width / W, sy = sr.height / H;
  const items = [];
  svg.querySelectorAll('text').forEach((t, i) => {
    if (!t.textContent.trim()) return;
    const r = t.getBoundingClientRect();
    items.push({i, text: t.textContent.trim().slice(0, 48), x: (r.left - sr.left) / sx, y: (r.top - sr.top) / sy,
                w: r.width / sx, h: r.height / sy, max: t.getAttribute('data-max-width') ? parseFloat(t.getAttribute('data-max-width')) : null});
  });
  return {W, H, items};
}
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("svg")
    ap.add_argument("--margin", type=float, default=0.04, help="safe margin as a fraction of the shorter side")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    from playwright.sync_api import sync_playwright
    svg = open(a.svg, encoding="utf-8").read()
    html = f"<!doctype html><meta charset=utf-8><style>html,body{{margin:0}}svg{{display:block}}</style>{svg}"
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1600, "height": 1600})
        pg.set_content(html)
        pg.evaluate("document.fonts && document.fonts.ready")
        pg.wait_for_timeout(150)
        data = pg.evaluate(JS, a.margin)
        b.close()
    W, H, items = data["W"], data["H"], data["items"]
    m = a.margin * min(W, H)
    problems = []
    for t in items:
        if t["x"] < m - 0.5 or t["y"] < m - 0.5 or t["x"] + t["w"] > W - m + 0.5 or t["y"] + t["h"] > H - m + 0.5:
            outside = t["x"] < 0 or t["y"] < 0 or t["x"] + t["w"] > W or t["y"] + t["h"] > H
            problems.append({"type": "outside-canvas" if outside else "margin", "text": t["text"],
                             "box": [round(t["x"]), round(t["y"]), round(t["w"]), round(t["h"])]})
        if t["max"] and t["w"] > t["max"] + 0.5:
            problems.append({"type": "too-wide", "text": t["text"], "width": round(t["w"]), "max": t["max"]})
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            A, B = items[i], items[j]
            ox = min(A["x"] + A["w"], B["x"] + B["w"]) - max(A["x"], B["x"])
            oy = min(A["y"] + A["h"], B["y"] + B["h"]) - max(A["y"], B["y"])
            if ox > 2 and oy > 2 and ox * oy > 0.15 * min(A["w"] * A["h"], B["w"] * B["h"]):
                problems.append({"type": "overlap", "a": A["text"], "b": B["text"], "overlap_px": [round(ox), round(oy)]})
    if a.json:
        print(json.dumps({"canvas": [W, H], "texts": len(items), "problems": problems}, indent=2))
    else:
        print(f"canvas {W:.0f}x{H:.0f}, {len(items)} text elements, safe margin {m:.0f}px")
        for p in problems:
            print("CHECK", json.dumps(p, ensure_ascii=False))
        if not problems:
            print("ok: no text problems measured")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
