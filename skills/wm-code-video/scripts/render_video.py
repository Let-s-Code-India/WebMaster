#!/usr/bin/env python3
"""Render a web page to video deterministically: seek to time t, screenshot, repeat, then encode.

Why seek instead of screen-recording: every frame is a pure function of time, so output never drops
frames, never depends on machine speed, and can be resumed after a tool-call timeout.

Page contract (any ONE of these):
  1. window.__wmSeek(t_seconds)  - you draw the scene for time t (canvas, GSAP timeline.seek, custom JS).
  2. Plain CSS animations / transitions / WAAPI: the script pauses document.getAnimations() and sets
     currentTime = t * 1000 for every animation.
Optional: set window.__wmReady = true (or a Promise on window.__wmReadyPromise) when fonts/images are loaded.
Forbidden inside a scene: Date.now(), Math.random() without a seed, network requests, autoplay media.

Commands:
  render_video.py frames --html scene.html --out frames/ --width 1280 --height 720 --fps 30 --duration 8
        [--format jpeg|png] [--quality 92] [--time-limit 240] [--start 0 --end N]
     Resumable: existing frames are skipped. Exits 3 when --time-limit is reached; run the SAME command again.
  render_video.py encode --frames frames/ --fps 30 --out out/hero [--crf 22] [--webm] [--poster]
  render_video.py plan --probe probe.json --width 1920 --height 1080 --fps 30 --duration 12 [--budget-sec 240]
"""
import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
import time


SEEK_JS = """
async (t) => {
  if (typeof window.__wmSeek === 'function') { await window.__wmSeek(t); }
  else {
    for (const a of document.getAnimations()) { try { a.pause(); a.currentTime = t * 1000; } catch (e) {} }
  }
  await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
}
"""


def cmd_frames(a):
    from playwright.sync_api import sync_playwright
    total = int(round(a.duration * a.fps))
    start = a.start
    end = total if a.end is None else min(a.end, total)
    os.makedirs(a.out, exist_ok=True)
    ext = "jpg" if a.format == "jpeg" else "png"
    todo = [i for i in range(start, end) if not os.path.exists(os.path.join(a.out, f"frame_{i:05d}.{ext}"))]
    if not todo:
        print(f"All {end - start} frames already rendered in {a.out}")
        return 0
    t0 = time.time()
    done = 0
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": a.width, "height": a.height}, device_scale_factor=a.scale)
        page.goto("file://" + os.path.abspath(a.html))
        try:
            page.wait_for_function("document.fonts ? document.fonts.status !== 'loading' : true", timeout=15000)
            page.evaluate("async () => { if (window.__wmReadyPromise) await window.__wmReadyPromise; }")
            if page.evaluate("typeof window.__wmReady !== 'undefined'"):
                page.wait_for_function("window.__wmReady === true", timeout=20000)
        except Exception as e:  # noqa
            print("warning: readiness wait ended early:", str(e).splitlines()[0][:100])
        for i in todo:
            if a.time_limit and (time.time() - t0) > a.time_limit:
                browser.close()
                print(f"PARTIAL: rendered {done} frames this run; {len(todo) - done} remain. Re-run the same command to continue.")
                return 3
            page.evaluate(SEEK_JS, i / a.fps)
            kw = {"type": a.format}
            if a.format == "jpeg":
                kw["quality"] = a.quality
            page.screenshot(path=os.path.join(a.out, f"frame_{i:05d}.{ext}"), **kw)
            done += 1
        browser.close()
    dt = time.time() - t0
    print(f"Rendered {done} frames in {dt:.1f}s ({dt / max(done, 1) * 1000:.0f} ms/frame) -> {a.out}")
    return 0


def run_ff(args):
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], capture_output=True, text=True)
    if r.returncode != 0:
        print("ffmpeg error:", r.stderr[:400])
        sys.exit(2)


def cmd_encode(a):
    files = sorted(glob.glob(os.path.join(a.frames, "frame_*.jpg")) + glob.glob(os.path.join(a.frames, "frame_*.png")))
    if not files:
        print("no frames found in", a.frames)
        return 2
    ext = os.path.splitext(files[0])[1]
    pattern = os.path.join(a.frames, f"frame_%05d{ext}")
    base = a.out
    os.makedirs(os.path.dirname(os.path.abspath(base)) or ".", exist_ok=True)
    vf = "scale=trunc(iw/2)*2:trunc(ih/2)*2"
    run_ff(["-framerate", str(a.fps), "-i", pattern, "-vf", vf, "-c:v", "libx264", "-preset", a.preset,
            "-crf", str(a.crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", base + ".mp4"])
    outs = [base + ".mp4"]
    if a.webm:
        run_ff(["-framerate", str(a.fps), "-i", pattern, "-vf", vf, "-c:v", "libvpx-vp9", "-b:v", "0",
                "-crf", str(a.crf + 8), "-row-mt", "1", "-pix_fmt", "yuv420p", "-an", base + ".webm"])
        outs.append(base + ".webm")
    if a.poster:
        shutil.copy(files[0], base + "-poster" + ext)
        run_ff(["-i", files[0], "-quality", "82", base + "-poster.webp"])
        outs += [base + "-poster" + ext, base + "-poster.webp"]
    for o in outs:
        print(f"{os.path.getsize(o) / 1024:8.0f} KB  {o}")
    return 0


def cmd_plan(a):
    probe = json.load(open(a.probe))
    b = probe.get("bench", {})
    if not b.get("ran"):
        print("Probe has no benchmark. Run capability_probe.py --bench first. Fallback plan: 1280x720, 24 fps, at most 8 s.")
        return 0
    per_px = (b["capture_ms_per_frame"] + b["encode_ms_per_frame"]) / (b["width"] * b["height"])
    ms = per_px * a.width * a.height * a.complexity
    frames = int(round(a.duration * a.fps))
    per_call = max(int(a.budget_sec * 1000 / ms), 1)
    calls = -(-frames // per_call)
    print(f"Scene {a.width}x{a.height} @ {a.fps}fps x {a.duration}s = {frames} frames")
    print(f"Estimated {ms:.0f} ms/frame (complexity x{a.complexity}) -> {per_call} frames per {a.budget_sec}s call -> {calls} call(s)")
    print(f"Estimated total render time: {frames * ms / 1000:.0f}s. Tell the user the real number before starting.")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("frames")
    f.add_argument("--html", required=True)
    f.add_argument("--out", required=True)
    f.add_argument("--width", type=int, default=1280)
    f.add_argument("--height", type=int, default=720)
    f.add_argument("--fps", type=int, default=30)
    f.add_argument("--duration", type=float, required=True)
    f.add_argument("--format", choices=["jpeg", "png"], default="jpeg")
    f.add_argument("--quality", type=int, default=92)
    f.add_argument("--scale", type=float, default=1.0, help="device scale factor (2 = retina-sharp text, 4x pixels)")
    f.add_argument("--time-limit", type=float, default=0, help="stop after N seconds (exit 3) so the call never times out")
    f.add_argument("--start", type=int, default=0)
    f.add_argument("--end", type=int, default=None)
    f.set_defaults(fn=cmd_frames)
    e = sub.add_parser("encode")
    e.add_argument("--frames", required=True)
    e.add_argument("--fps", type=int, default=30)
    e.add_argument("--out", required=True, help="output path without extension")
    e.add_argument("--crf", type=int, default=22)
    e.add_argument("--preset", default="medium")
    e.add_argument("--webm", action="store_true")
    e.add_argument("--poster", action="store_true")
    e.set_defaults(fn=cmd_encode)
    pl = sub.add_parser("plan")
    pl.add_argument("--probe", required=True)
    pl.add_argument("--width", type=int, default=1280)
    pl.add_argument("--height", type=int, default=720)
    pl.add_argument("--fps", type=int, default=30)
    pl.add_argument("--duration", type=float, default=10)
    pl.add_argument("--budget-sec", type=int, default=240)
    pl.add_argument("--complexity", type=float, default=1.0, help="multiply cost for heavy scenes (blur, WebGL, many layers)")
    pl.set_defaults(fn=cmd_plan)
    a = ap.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
