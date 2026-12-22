#!/usr/bin/env python3
"""Responsive QA by measurement first, pictures second.

  python3 viewport_shots.py --file site/index.html --out qa/ [--widths 375,768,1280,1920] [--sheet] [--downscale 0.5]
  python3 viewport_shots.py --url http://localhost:3000 --out qa/ --scroll-through --reduced-motion

For every viewport width it records: horizontal overflow (with the offending elements), tiny tap targets,
broken images, console errors, page errors, failed or 4xx/5xx requests, and writes a full-page screenshot.
--sheet merges all shots into one downscaled contact sheet so a model can inspect every breakpoint with ONE image.
Exit code 1 if any measured problem exists. Requires: playwright (python) with Chromium; Pillow for --sheet/--downscale.
"""
import argparse, json, os, sys

MEASURE_JS = r"""
() => {
  const vw = document.documentElement.clientWidth;
  const sel = (el) => { let s = el.tagName.toLowerCase(); if (el.id) s += '#' + el.id; else if (el.className && typeof el.className === 'string') s += '.' + el.className.trim().split(/\s+/).slice(0,2).join('.'); return s; };
  const over = [];
  document.querySelectorAll('body *').forEach(el => {
    const r = el.getBoundingClientRect();
    if (r.width > 0 && (r.right > vw + 1 || r.left < -1)) {
      const cs = getComputedStyle(el);
      if (cs.position !== 'fixed' && cs.visibility !== 'hidden') over.push({el: sel(el), right: Math.round(r.right), left: Math.round(r.left)});
    }
  });
  const tiny = [];
  document.querySelectorAll('a[href],button,input:not([type=hidden]),select,textarea,[role=button],[role=link]').forEach(el => {
    const r = el.getBoundingClientRect(); const cs = getComputedStyle(el);
    if (r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && (r.width < 24 || r.height < 24)) tiny.push({el: sel(el), w: Math.round(r.width), h: Math.round(r.height)});
  });
  const broken = [...document.images].filter(i => i.complete && i.naturalWidth === 0 && i.src).map(i => i.src.slice(0, 90));
  const small = [...document.querySelectorAll('p,li,span,a,td,label')].filter(e => e.childNodes.length && parseFloat(getComputedStyle(e).fontSize) < 12 && e.textContent.trim()).length;
  return {viewport: vw, scrollWidth: document.documentElement.scrollWidth, overflowX: document.documentElement.scrollWidth > vw + 1,
          overflowing: over.slice(0, 8), tinyTargets: tiny.slice(0, 8), tinyTargetCount: tiny.length, brokenImages: broken, smallTextCount: small,
          docHeight: document.documentElement.scrollHeight};
}
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--url")
    g.add_argument("--file")
    ap.add_argument("--out", default="qa")
    ap.add_argument("--widths", default="375,768,1280,1920")
    ap.add_argument("--height", type=int, default=900)
    ap.add_argument("--wait-ms", type=int, default=600)
    ap.add_argument("--scroll-through", action="store_true", help="scroll the page once to trigger lazy loading and reveals")
    ap.add_argument("--reduced-motion", action="store_true")
    ap.add_argument("--viewport-only", action="store_true", help="screenshot only the first viewport instead of full page")
    ap.add_argument("--downscale", type=float, default=1.0)
    ap.add_argument("--sheet", action="store_true")
    a = ap.parse_args()
    from playwright.sync_api import sync_playwright
    url = a.url or "file://" + os.path.abspath(a.file)
    os.makedirs(a.out, exist_ok=True)
    report, shots = [], []
    with sync_playwright() as p:
        b = p.chromium.launch()
        for w in [int(x) for x in a.widths.split(",")]:
            ctx = b.new_context(viewport={"width": w, "height": a.height}, reduced_motion="reduce" if a.reduced_motion else "no-preference",
                                device_scale_factor=1, is_mobile=w < 600, has_touch=w < 600)
            pg = ctx.new_page()
            errs, failed = [], []
            pg.on("console", lambda m: errs.append(m.text[:140]) if m.type == "error" else None)
            pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:140]))
            pg.on("requestfailed", lambda r: failed.append(f"{r.url[:90]} ({r.failure})"))
            pg.on("response", lambda r: failed.append(f"{r.url[:90]} -> {r.status}") if r.status >= 400 else None)
            pg.goto(url, wait_until="load")
            if a.scroll_through:
                pg.evaluate("async () => { const h = document.documentElement.scrollHeight; for (let y = 0; y < h; y += 500) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 80)); } window.scrollTo(0, 0); }")
            pg.wait_for_timeout(a.wait_ms)
            m = pg.evaluate(MEASURE_JS)
            path = os.path.join(a.out, f"w{w}.png")
            pg.screenshot(path=path, full_page=not a.viewport_only)
            m.update({"width": w, "screenshot": path, "consoleErrors": errs[:6], "failedRequests": failed[:6]})
            problems = []
            if m["overflowX"]: problems.append("horizontal overflow")
            if w <= 768 and m["tinyTargetCount"]: problems.append(f"{m['tinyTargetCount']} tap targets under 24px")
            if m["brokenImages"]: problems.append("broken images")
            if errs: problems.append("console/page errors")
            if failed: problems.append("failed requests")
            m["problems"] = problems
            report.append(m); shots.append(path)
            ctx.close()
        b.close()
    if a.downscale != 1.0 or a.sheet:
        from PIL import Image
        ims = []
        for s in shots:
            im = Image.open(s)
            if a.downscale != 1.0:
                im = im.resize((max(1, int(im.width * a.downscale)), max(1, int(im.height * a.downscale))), Image.LANCZOS)
                im.save(s)
            ims.append(im)
        if a.sheet:
            H = min(max(i.height for i in ims), 1400)
            tiles = [i.resize((max(1, int(i.width * H / i.height)), H), Image.LANCZOS) if i.height != H else i for i in ims]
            total = sum(t.width for t in tiles) + 20 * (len(tiles) + 1)
            sheet = Image.new("RGB", (total, H + 40), (235, 232, 226))
            x = 20
            for t in tiles:
                sheet.paste(t.convert("RGB"), (x, 20)); x += t.width + 20
            if sheet.width > 2000:
                sheet = sheet.resize((2000, int(sheet.height * 2000 / sheet.width)), Image.LANCZOS)
            sheet.save(os.path.join(a.out, "sheet.png"))
    json.dump(report, open(os.path.join(a.out, "report.json"), "w"), indent=1)
    bad = 0
    for m in report:
        flag = "OK   " if not m["problems"] else "CHECK"
        bad += bool(m["problems"])
        print(f"{flag} {m['width']:>5}px  height {m['docHeight']:>6}  {', '.join(m['problems']) or 'no measured problems'}")
        for o in m["overflowing"][:3]:
            print(f"        overflow: {o['el']} right={o['right']} left={o['left']}")
        for t in m["tinyTargets"][:2]:
            print(f"        tiny target: {t['el']} {t['w']}x{t['h']}")
        for e in m["consoleErrors"][:2]:
            print(f"        console: {e}")
    print(f"report: {os.path.join(a.out, 'report.json')}" + (f" | sheet: {os.path.join(a.out, 'sheet.png')}" if a.sheet else ""))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
