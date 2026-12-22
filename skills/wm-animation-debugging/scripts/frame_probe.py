#!/usr/bin/env python3
"""Measure animation smoothness and layout stability of a page while it runs (and optionally scrolls).

  python3 frame_probe.py --file index.html --duration 6 --scroll --cpu-throttle 4
  python3 frame_probe.py --url http://localhost:4173 --width 390 --json

Collects, in a real browser: requestAnimationFrame frame times (mean, p95, worst, jank frames over 2x budget),
long tasks (over 50 ms), cumulative layout shift, console errors. Headless software rendering makes absolute
numbers pessimistic and not representative of a phone: compare BEFORE and AFTER on the same machine and
use --cpu-throttle to stress. Exit code 1 if jank or layout-shift thresholds are exceeded.
Requires: playwright (python) with Chromium.
"""
import argparse, json, os, sys

INIT = """
(() => {
  const S = window.__wm = { cls: 0, shifts: [], long: [] };
  try { new PerformanceObserver(l => { for (const e of l.getEntries()) if (!e.hadRecentInput) { S.cls += e.value; S.shifts.push(+e.value.toFixed(4)); } }).observe({type: 'layout-shift', buffered: true}); } catch (e) {}
  try { new PerformanceObserver(l => { for (const e of l.getEntries()) S.long.push(Math.round(e.duration)); }).observe({type: 'longtask', buffered: true}); } catch (e) {}
})();
"""

RUN = """
async ({duration, scroll}) => {
  const deltas = []; let last = performance.now(); const t0 = last;
  const maxY = Math.max(0, document.documentElement.scrollHeight - innerHeight);
  await new Promise(res => {
    const tick = (now) => {
      deltas.push(now - last); last = now;
      if (scroll && maxY > 0) window.scrollTo(0, maxY * Math.min(1, (now - t0) / (duration * 1000)));
      if (now - t0 < duration * 1000) requestAnimationFrame(tick); else res();
    };
    requestAnimationFrame(tick);
  });
  deltas.shift();
  return {deltas, cls: window.__wm.cls, shifts: window.__wm.shifts, long: window.__wm.long, scrollHeight: document.documentElement.scrollHeight};
}
"""


def pct(sorted_vals, p):
    if not sorted_vals:
        return 0.0
    k = min(len(sorted_vals) - 1, int(round(p / 100 * (len(sorted_vals) - 1))))
    return sorted_vals[k]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--url")
    g.add_argument("--file")
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=800)
    ap.add_argument("--duration", type=float, default=5.0)
    ap.add_argument("--scroll", action="store_true", help="scroll top to bottom during the measurement")
    ap.add_argument("--cpu-throttle", type=float, default=1.0, help="CPU slowdown factor (4 approximates a mid-range phone)")
    ap.add_argument("--budget-ms", type=float, default=16.7, help="frame budget (16.7 for 60 Hz, 8.3 for 120 Hz)")
    ap.add_argument("--max-jank-pct", type=float, default=10.0)
    ap.add_argument("--max-cls", type=float, default=0.1)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    from playwright.sync_api import sync_playwright
    url = a.url or "file://" + os.path.abspath(a.file)
    errs = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": a.width, "height": a.height}, is_mobile=a.width < 600)
        pg = ctx.new_page()
        pg.add_init_script(INIT)
        pg.on("console", lambda m: errs.append(m.text[:120]) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)[:120]))
        if a.cpu_throttle > 1:
            cdp = ctx.new_cdp_session(pg)
            cdp.send("Emulation.setCPUThrottlingRate", {"rate": a.cpu_throttle})
        pg.goto(url, wait_until="load")
        pg.wait_for_timeout(400)
        r = pg.evaluate(RUN, {"duration": a.duration, "scroll": a.scroll})
        b.close()
    d = sorted(r["deltas"])
    n = len(d)
    mean = sum(d) / n if n else 0
    jank = sum(1 for x in r["deltas"] if x > 2 * a.budget_ms)
    out = {"frames": n, "mean_ms": round(mean, 1), "fps_estimate": round(1000 / mean, 1) if mean else 0, "p95_ms": round(pct(d, 95), 1),
           "worst_ms": round(d[-1], 1) if d else 0, "jank_frames": jank, "jank_pct": round(100 * jank / n, 1) if n else 0,
           "long_tasks_ms": r["long"][:10], "long_task_count": len(r["long"]), "cls": round(r["cls"], 4), "layout_shifts": r["shifts"][:8],
           "console_errors": errs[:5], "cpu_throttle": a.cpu_throttle, "page_height": r["scrollHeight"]}
    bad = out["jank_pct"] > a.max_jank_pct or out["cls"] > a.max_cls
    if a.json:
        print(json.dumps(out, indent=2))
    else:
        print(f"frames {out['frames']}  mean {out['mean_ms']} ms (~{out['fps_estimate']} fps)  p95 {out['p95_ms']} ms  worst {out['worst_ms']} ms")
        print(f"jank frames (>{2 * a.budget_ms:.0f} ms): {out['jank_frames']} ({out['jank_pct']}%)  long tasks: {out['long_task_count']} {out['long_tasks_ms']}")
        print(f"CLS: {out['cls']} {out['layout_shifts']}  console errors: {len(errs)}  cpu throttle: x{a.cpu_throttle}")
        print("RESULT:", "CHECK (thresholds exceeded)" if bad else "OK within thresholds", "| headless numbers are relative, not device truth")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
