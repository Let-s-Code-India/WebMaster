#!/usr/bin/env python3
"""Web Master capability probe (Python 3.8+, standard library only).

Detects what the current machine/agent environment can do and, with --bench,
measures how fast it can render and encode video frames. The result decides the
Web Master level (minimal / lite / standard / pro) and how big a video job can be.

Usage:
  python3 capability_probe.py                # JSON to stdout
  python3 capability_probe.py --human        # readable summary
  python3 capability_probe.py --bench        # also measure render+encode speed
  python3 capability_probe.py --bench --budget-sec 240 --call-limit-sec 300 --out probe.json

Nothing here is a fixed promise: --bench numbers are measurements of THIS machine.
"""
import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import time


def run(cmd, timeout=20):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return (p.stdout or p.stderr or "").strip()
    except Exception:
        return None


def tool(name, args=("--version",)):
    path = shutil.which(name)
    if not path:
        return None
    out = run([path, *args]) or ""
    return {"path": path, "version": out.splitlines()[0] if out else None}


def cpu_count():
    try:
        n = len(os.sched_getaffinity(0))
    except Exception:
        n = os.cpu_count() or 1
    quota = None
    for p in ("/sys/fs/cgroup/cpu.max",):
        try:
            with open(p) as f:
                q, per = f.read().split()[:2]
                if q != "max":
                    quota = float(q) / float(per)
        except Exception:
            pass
    return n, (round(quota, 2) if quota else None)


def mem_gb():
    try:
        with open("/proc/meminfo") as f:
            for line in f:
                if line.startswith("MemTotal"):
                    return round(int(line.split()[1]) / 1024 / 1024, 2)
    except Exception:
        pass
    try:
        return round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1024 ** 3, 2)
    except Exception:
        return None


def playwright_info():
    info = {"python_module": False, "chromium_executable": None, "launchable": False}
    try:
        from playwright.sync_api import sync_playwright  # noqa
        info["python_module"] = True
        with sync_playwright() as p:
            exe = p.chromium.executable_path
            info["chromium_executable"] = exe if exe and os.path.exists(exe) else None
    except Exception as e:  # module missing or browsers not installed
        info["error"] = str(e).splitlines()[0][:160]
    return info


def system_browsers():
    found = {}
    for n in ("google-chrome", "chromium", "chromium-browser", "chrome", "msedge", "firefox"):
        p = shutil.which(n)
        if p:
            found[n] = p
    return found


def make_bench_page(path):
    boxes = "".join(
        f"<div class=b style='left:{(i*37)%1100}px;top:{(i*53)%600}px;background:hsl({i*9},55%,52%)'></div>"
        for i in range(60)
    )
    html = (
        "<!doctype html><meta charset=utf-8><style>html,body{margin:0;background:linear-gradient(135deg,#1c1a17,#3a2d24);"
        "overflow:hidden;font:700 64px Georgia,serif;color:#f1e7d6}.b{position:absolute;width:90px;height:90px;"
        "border-radius:18px;box-shadow:0 10px 30px rgba(0,0,0,.35)}h1{position:absolute;left:60px;top:260px;margin:0}"
        "</style><h1>Web Master benchmark</h1>" + boxes +
        "<script>window.__wmSeek=t=>{document.querySelectorAll('.b').forEach((e,i)=>{e.style.transform="
        "`translate(${Math.sin(t*2+i)*80}px,${Math.cos(t*2+i)*60}px) rotate(${t*60+i*7}deg)`})}</script>"
    )
    with open(path, "w") as f:
        f.write(html)


def bench(width=1280, height=720, frames=14):
    out = {"ran": False}
    if not (shutil.which("ffmpeg")):
        out["reason"] = "ffmpeg missing"
        return out
    try:
        from playwright.sync_api import sync_playwright
    except Exception:
        out["reason"] = "playwright python module missing"
        return out
    tmp = tempfile.mkdtemp(prefix="wm_bench_")
    page_path = os.path.join(tmp, "bench.html")
    make_bench_page(page_path)
    try:
        with sync_playwright() as p:
            t_launch = time.perf_counter()
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": width, "height": height})
            page.goto("file://" + page_path)
            launch_ms = (time.perf_counter() - t_launch) * 1000
            page.evaluate("window.__wmSeek(0)")
            page.screenshot(type="jpeg", quality=90)  # warm-up
            t0 = time.perf_counter()
            for i in range(frames):
                page.evaluate(f"window.__wmSeek({i / 30})")
                data = page.screenshot(type="jpeg", quality=90)
                with open(os.path.join(tmp, f"f_{i:04d}.jpg"), "wb") as fh:
                    fh.write(data)
            capture_ms = (time.perf_counter() - t0) / frames * 1000
            browser.close()
        t1 = time.perf_counter()
        r = subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-i", os.path.join(tmp, "f_%04d.jpg"),
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p",
             os.path.join(tmp, "out.mp4")], capture_output=True, text=True)
        encode_ms = (time.perf_counter() - t1) / frames * 1000
        if r.returncode != 0:
            out["reason"] = "ffmpeg failed: " + (r.stderr or "")[:200]
            return out
        out.update({"ran": True, "width": width, "height": height, "frames": frames,
                    "browser_launch_ms": round(launch_ms), "capture_ms_per_frame": round(capture_ms, 1),
                    "encode_ms_per_frame": round(encode_ms, 1),
                    "note": "Scene is moderately complex (60 shadowed boxes + gradient). Heavier scenes cost more."})
    except Exception as e:
        out["reason"] = f"bench error: {str(e).splitlines()[0][:200]}"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return out


def plan_table(b, budget_sec):
    """Translate measured ms/frame into what fits in one tool call of budget_sec seconds."""
    if not b.get("ran"):
        return []
    base_px = b["width"] * b["height"]
    per_frame_base = b["capture_ms_per_frame"] + b["encode_ms_per_frame"]
    rows = []
    for (w, h) in ((854, 480), (1280, 720), (1920, 1080)):
        ms = per_frame_base * (w * h) / base_px
        for fps in (24, 30, 60):
            frames_per_call = int(budget_sec * 1000 / ms)
            rows.append({
                "resolution": f"{w}x{h}", "fps": fps, "est_ms_per_frame": round(ms, 1),
                "frames_per_call": frames_per_call,
                "seconds_of_video_per_call": round(frames_per_call / fps, 1),
                "calls_for_10s": round(10 * fps / max(frames_per_call, 1) + 0.4999),
                "calls_for_15s": round(15 * fps / max(frames_per_call, 1) + 0.4999),
            })
    return rows


def classify(caps):
    f = caps["features"]
    cpus = caps["cpu"]["effective"]
    mem = caps["memory_gb"] or 0
    if not f["render_images"]:
        return "minimal"
    if not f["render_video"]:
        return "lite"
    if cpus >= 8 and mem >= 16:
        return "pro"
    if cpus >= 4 and mem >= 8:
        return "standard"
    return "lite"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bench", action="store_true", help="measure frame capture + encode speed")
    ap.add_argument("--budget-sec", type=int, default=240, help="seconds one tool call may safely run (default 240)")
    ap.add_argument("--call-limit-sec", type=int, default=None, help="hard per-command limit if known (informational)")
    ap.add_argument("--human", action="store_true")
    ap.add_argument("--out", help="also write JSON here")
    a = ap.parse_args()

    n, quota = cpu_count()
    pw = playwright_info()
    sysb = system_browsers()
    ff = tool("ffmpeg", ("-version",))
    caps = {
        "platform": {"os": platform.system(), "release": platform.release(), "machine": platform.machine()},
        "cpu": {"logical": n, "cgroup_quota": quota, "effective": min(n, quota) if quota else n},
        "memory_gb": mem_gb(),
        "disk_free_gb": round(shutil.disk_usage(os.getcwd()).free / 1024 ** 3, 1),
        "tools": {
            "python": {"version": platform.python_version()},
            "node": tool("node"), "npm": tool("npm"), "git": tool("git"),
            "ffmpeg": ff, "ffprobe": tool("ffprobe", ("-version",)),
            "bun": tool("bun"), "pnpm": tool("pnpm"),
        },
        "browser": {"playwright": pw, "system_browsers": sysb},
    }
    has_browser = bool(pw.get("chromium_executable") or sysb)
    caps["features"] = {
        "render_images": has_browser,
        "render_video": bool(has_browser and ff and pw.get("python_module")),
        "screenshots_for_qa": has_browser,
        "run_node_build": bool(caps["tools"]["node"] and caps["tools"]["npm"]),
        "git": bool(caps["tools"]["git"]),
    }
    caps["level"] = classify(caps)
    caps["level_meaning"] = {
        "minimal": "No browser: write code-only animations/SVG, no rendering, no screenshots. Say so to the user.",
        "lite": "Short clips (5-15 s), modest resolution, chunked rendering, measured QA instead of many screenshots.",
        "standard": "Medium clips, 720p-1080p, parallel-safe chunks, fuller QA matrix.",
        "pro": "Long or high-resolution renders, full QA matrix, heavier WebGL/video work.",
    }[caps["level"]]
    caps["time_limit_note"] = (
        f"Plan each tool call to finish within {a.budget_sec}s"
        + (f" (hard limit reported: {a.call_limit_sec}s)" if a.call_limit_sec else "")
        + "; split longer jobs into resumable chunks."
    )
    if a.bench:
        caps["bench"] = bench()
        caps["video_plan"] = plan_table(caps["bench"], a.budget_sec)
    text = json.dumps(caps, indent=2)
    if a.out:
        with open(a.out, "w") as f:
            f.write(text)
    if a.human:
        f = caps["features"]
        print(f"Level: {caps['level'].upper()} - {caps['level_meaning']}")
        print(f"CPU: {caps['cpu']['effective']} effective | RAM: {caps['memory_gb']} GB | disk free: {caps['disk_free_gb']} GB")
        print("Tools: " + ", ".join(k for k, v in caps["tools"].items() if v))
        print(f"Render images: {f['render_images']} | Render video: {f['render_video']} | Node build: {f['run_node_build']}")
        b = caps.get("bench")
        if b and b.get("ran"):
            print(f"Bench @{b['width']}x{b['height']}: capture {b['capture_ms_per_frame']} ms/frame, encode {b['encode_ms_per_frame']} ms/frame")
            for r in caps["video_plan"]:
                if r["fps"] in (24, 30):
                    print(f"  {r['resolution']} @{r['fps']}fps: {r['seconds_of_video_per_call']}s of video per {a.budget_sec}s call; 10s clip = {r['calls_for_10s']} call(s)")
        elif b:
            print("Bench skipped:", b.get("reason"))
        print(caps["time_limit_note"])
    else:
        print(text)


if __name__ == "__main__":
    sys.exit(main())
