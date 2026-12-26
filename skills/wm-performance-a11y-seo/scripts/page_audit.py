#!/usr/bin/env python3
"""Rendered-DOM audit for SEO, accessibility basics and performance hints (heuristic, not a Lighthouse replacement).

  python3 page_audit.py --file dist/index.html     |     python3 page_audit.py --url http://localhost:4173 [--json]

Loads the page in Chromium (mobile viewport by default) and checks: title/description/canonical/lang/viewport,
Open Graph, heading structure, image alt + dimensions + weight, link/button/input names, landmarks, contrast-free
semantic checks, CLS-prone images, render-blocking scripts, resource weight, console errors.
Use Lighthouse/axe in CI for the full standard; use this for the fast loop. Exit 1 on any FAIL.
"""
import argparse, json, os, sys

JS = r"""
() => {
  const q = (s) => [...document.querySelectorAll(s)];
  const meta = (n) => (document.querySelector(`meta[name="${n}"]`) || {}).content || '';
  const prop = (n) => (document.querySelector(`meta[property="${n}"]`) || {}).content || '';
  const name = (el) => (el.getAttribute('aria-label') || el.getAttribute('aria-labelledby') || el.textContent || el.getAttribute('title') || (el.querySelector('img[alt]') || {}).alt || '').trim();
  const heads = q('h1,h2,h3,h4,h5,h6').map(h => +h.tagName[1]);
  let skips = 0; for (let i = 1; i < heads.length; i++) if (heads[i] - heads[i-1] > 1) skips++;
  const res = performance.getEntriesByType('resource');
  const imgs = q('img');
  return {
    title: document.title, desc: meta('description'), canonical: (document.querySelector('link[rel=canonical]') || {}).href || '',
    lang: document.documentElement.lang, viewport: meta('viewport'), themeColor: meta('theme-color'),
    og: {title: prop('og:title'), desc: prop('og:description'), image: prop('og:image')}, favicon: !!document.querySelector('link[rel~=icon]'),
    jsonld: q('script[type="application/ld+json"]').length,
    h1: q('h1').length, headingSkips: skips,
    imgNoAlt: imgs.filter(i => !i.hasAttribute('alt')).length, imgNoDims: imgs.filter(i => !(i.getAttribute('width') && i.getAttribute('height')) && !getComputedStyle(i).aspectRatio.match(/\d/)).length,
    imgNoLazyBelow: imgs.filter(i => i.getBoundingClientRect().top > innerHeight * 1.5 && i.loading !== 'lazy').length,
    linkNoName: q('a[href]').filter(a => !name(a)).length, buttonNoName: q('button,[role=button]').filter(b => !name(b)).length,
    inputNoLabel: q('input:not([type=hidden]):not([type=submit]):not([type=button]),select,textarea').filter(i => !(i.labels && i.labels.length) && !i.getAttribute('aria-label') && !i.getAttribute('aria-labelledby')).length,
    landmarks: {main: q('main,[role=main]').length, nav: q('nav,[role=navigation]').length, header: q('header,[role=banner]').length, footer: q('footer,[role=contentinfo]').length},
    skipLink: !!q('a[href^="#"]').find(a => /skip/i.test(a.textContent)),
    blockingScripts: q('head script[src]:not([async]):not([defer]):not([type=module])').length,
    resources: res.length, transferKB: Math.round(res.reduce((s, r) => s + (r.transferSize || 0), 0) / 1024),
    bigImages: res.filter(r => r.initiatorType === 'img' && (r.transferSize || 0) > 300 * 1024).map(r => r.name.slice(-60)),
    positiveTabindex: q('[tabindex]').filter(e => +e.getAttribute('tabindex') > 0).length,
    autoplayMedia: q('video[autoplay],audio[autoplay]').filter(v => !v.muted && !v.hasAttribute('muted')).length,
    reducedMotionCss: [...document.styleSheets].some(s => { try { return [...s.cssRules].some(r => r.media && /prefers-reduced-motion/.test(r.media.mediaText)); } catch (e) { return false; } }),
  };
}
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--url")
    g.add_argument("--file")
    ap.add_argument("--width", type=int, default=390)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    from playwright.sync_api import sync_playwright
    url = a.url or "file://" + os.path.abspath(a.file)
    errs = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": a.width, "height": 844})
        pg.on("console", lambda m: errs.append(m.text[:120]) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)[:120]))
        pg.goto(url, wait_until="load")
        pg.wait_for_timeout(500)
        d = pg.evaluate(JS)
        b.close()
    R = []

    def add(level, area, msg, fix=""):
        R.append({"level": level, "area": area, "message": msg, "fix": fix})

    t = d["title"]
    add("PASS" if 15 <= len(t) <= 65 else "FAIL" if not t else "WARN", "seo", f"title ({len(t)} chars): {t[:60]}", "Unique, descriptive, about 30-60 characters.")
    add("PASS" if 70 <= len(d["desc"]) <= 170 else "WARN" if d["desc"] else "FAIL", "seo", f"meta description ({len(d['desc'])} chars)", "Write a specific 120-160 character summary.")
    add("PASS" if d["canonical"] else "WARN", "seo", "canonical link" + ("" if d["canonical"] else " missing"), "Add <link rel=canonical> for indexable pages.")
    add("PASS" if d["lang"] else "FAIL", "a11y", f"html lang='{d['lang']}'", "Set <html lang> (e.g. en, hi).")
    add("PASS" if "width=device-width" in d["viewport"] else "FAIL", "responsive", "viewport meta", "Add width=device-width, initial-scale=1.")
    add("PASS" if all(d["og"].values()) else "WARN", "seo", "Open Graph title/description/image" + ("" if all(d["og"].values()) else " incomplete"), "Add og:title, og:description, og:image (1200x630).")
    add("PASS" if d["favicon"] else "WARN", "brand", "favicon link", "Add SVG/PNG favicon and apple-touch-icon.")
    add("PASS" if d["h1"] == 1 else "FAIL", "a11y", f"{d['h1']} <h1> element(s)", "Exactly one h1 per page.")
    add("PASS" if d["headingSkips"] == 0 else "WARN", "a11y", f"{d['headingSkips']} heading level skip(s)", "Do not jump from h2 to h4.")
    add("PASS" if d["imgNoAlt"] == 0 else "FAIL", "a11y", f"{d['imgNoAlt']} image(s) without alt attribute", "Describe meaningful images; use alt='' for decorative ones.")
    add("PASS" if d["imgNoDims"] == 0 else "WARN", "perf", f"{d['imgNoDims']} image(s) without width/height or aspect-ratio (layout shift risk)", "Set width and height attributes or aspect-ratio.")
    add("PASS" if d["imgNoLazyBelow"] == 0 else "WARN", "perf", f"{d['imgNoLazyBelow']} below-the-fold image(s) not lazy-loaded", "Add loading='lazy'; keep the LCP image eager with fetchpriority='high'.")
    add("PASS" if d["linkNoName"] == 0 else "FAIL", "a11y", f"{d['linkNoName']} link(s) without accessible name", "Add visible text or aria-label.")
    add("PASS" if d["buttonNoName"] == 0 else "FAIL", "a11y", f"{d['buttonNoName']} button(s) without accessible name", "Icon-only buttons need aria-label.")
    add("PASS" if d["inputNoLabel"] == 0 else "FAIL", "a11y", f"{d['inputNoLabel']} form control(s) without a label", "Use <label for> or aria-label.")
    add("PASS" if d["landmarks"]["main"] == 1 else "WARN", "a11y", f"landmarks: {d['landmarks']}", "One <main>, plus header/nav/footer.")
    add("PASS" if d["skipLink"] else "WARN", "a11y", "skip-to-content link" + ("" if d["skipLink"] else " not found"), "Add a first-focusable 'Skip to content' link.")
    add("PASS" if d["positiveTabindex"] == 0 else "WARN", "a11y", f"{d['positiveTabindex']} positive tabindex value(s)", "Use tabindex 0 or -1 only.")
    add("PASS" if d["autoplayMedia"] == 0 else "FAIL", "a11y", f"{d['autoplayMedia']} autoplaying media with sound", "Autoplay only muted, with controls or pause.")
    add("PASS" if d["blockingScripts"] == 0 else "WARN", "perf", f"{d['blockingScripts']} render-blocking script(s) in head", "Use defer or type=module.")
    add("PASS" if d["transferKB"] < 1500 else "WARN", "perf", f"{d['resources']} resources, {d['transferKB']} KB transferred (local files may read 0)", "Budget the initial load; compress and lazy-load.")
    add("PASS" if not d["bigImages"] else "WARN", "perf", f"{len(d['bigImages'])} image(s) over 300 KB", "Convert to AVIF/WebP and size to display dimensions.")
    add("PASS" if d["reducedMotionCss"] else "WARN", "a11y", "prefers-reduced-motion media query " + ("present" if d["reducedMotionCss"] else "not found in stylesheets"), "Provide a reduced-motion variant for animation.")
    add("PASS" if not errs else "FAIL", "quality", f"{len(errs)} console error(s)" + (f": {errs[0]}" if errs else ""), "Fix before launch.")
    add("PASS" if d["jsonld"] else "INFO", "seo", f"{d['jsonld']} JSON-LD block(s)", "Add Organization/Product/Article schema where relevant.")
    if a.json:
        print(json.dumps({"raw": d, "results": R}, indent=2))
    else:
        for r in R:
            print(f"{r['level']:<5} {r['area']:<10} {r['message']}" + (f"\n        fix: {r['fix']}" if r["level"] in ("FAIL", "WARN") else ""))
        c = {k: sum(r["level"] == k for r in R) for k in ("PASS", "WARN", "FAIL")}
        print(f"\nSummary: {c['PASS']} pass, {c['WARN']} warn, {c['FAIL']} fail")
    return 1 if any(r["level"] == "FAIL" for r in R) else 0


if __name__ == "__main__":
    sys.exit(main())
