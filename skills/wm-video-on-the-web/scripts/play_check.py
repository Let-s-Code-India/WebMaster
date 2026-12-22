#!/usr/bin/env python3
"""Check that <video> elements on a page really play (or correctly stay paused) in a browser.

  python3 play_check.py --file page.html            # normal motion: autoplay videos must advance
  python3 play_check.py --file page.html --reduced-motion   # videos with data-bg must be paused, poster visible
  python3 play_check.py --url http://localhost:4173 --wait-ms 2500 --json

For each video: readyState, error code, intrinsic size, whether it is playing and advancing, muted/loop/playsinline/poster
attributes, and whether the sources it offers are playable by this browser. Exit code 1 when a problem is found.
Serve pages over http for module scripts (file:// blocks ES modules in Chromium).
"""
import argparse, json, os, sys

JS = r"""
() => [...document.querySelectorAll('video')].map((v, i) => ({
  i, src: (v.currentSrc || v.src || '').split('/').pop(), paused: v.paused, t: +v.currentTime.toFixed(2), ready: v.readyState,
  err: v.error ? v.error.code : null, vw: v.videoWidth, vh: v.videoHeight, muted: v.muted, loop: v.loop,
  playsinline: v.hasAttribute('playsinline'), autoplay: v.hasAttribute('autoplay'), poster: !!v.getAttribute('poster'),
  bg: v.hasAttribute('data-bg'), preload: v.preload,
  sources: [...v.querySelectorAll('source')].map(s => ({type: s.type, ok: v.canPlayType(s.type) || 'no'}))
}))
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--url")
    g.add_argument("--file")
    ap.add_argument("--reduced-motion", action="store_true")
    ap.add_argument("--wait-ms", type=int, default=1800)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    from playwright.sync_api import sync_playwright
    url = a.url or "file://" + os.path.abspath(a.file)
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 1280, "height": 800}, reduced_motion="reduce" if a.reduced_motion else "no-preference")
        pg = ctx.new_page()
        pg.goto(url, wait_until="domcontentloaded")
        pg.wait_for_timeout(a.wait_ms)
        first = pg.evaluate(JS)
        pg.wait_for_timeout(700)
        second = pg.evaluate(JS)
        b.close()
    problems = []
    for v1, v2 in zip(first, second):
        advancing = v2["t"] > v1["t"] or (v2["t"] < v1["t"] and v2["loop"])
        v2["advancing"] = advancing
        name = v2["src"] or f"video#{v2['i']}"
        if v2["err"]:
            problems.append(f"{name}: media error {v2['err']}")
        if a.reduced_motion and v2["bg"]:
            if not v2["paused"]:
                problems.append(f"{name}: background video still playing under reduced motion")
            if not v2["poster"]:
                problems.append(f"{name}: no poster to show while paused")
        elif v2["autoplay"] or v2["bg"]:
            if not advancing:
                problems.append(f"{name}: autoplay video is not advancing (paused={v2['paused']}, ready={v2['ready']})")
            if not v2["muted"]:
                problems.append(f"{name}: autoplaying video is not muted")
            if not v2["playsinline"]:
                problems.append(f"{name}: missing playsinline (iOS will go fullscreen)")
            if not v2["poster"]:
                problems.append(f"{name}: no poster image")
        if v2["sources"] and not any(s["ok"] in ("probably", "maybe") for s in v2["sources"]):
            problems.append(f"{name}: no source playable in this browser")
    if a.json:
        print(json.dumps({"videos": second, "problems": problems}, indent=2))
    else:
        for v in second:
            print(f"video {v['src'] or v['i']}: {v['vw']}x{v['vh']} paused={v['paused']} t={v['t']}s advancing={v['advancing']} muted={v['muted']} loop={v['loop']} poster={v['poster']}")
        for pr in problems:
            print("CHECK", pr)
        if not second:
            print("no <video> elements found")
        if not problems and second:
            print("ok: playback behaves as expected")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
