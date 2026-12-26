#!/usr/bin/env python3
"""Render a long video in short parts, then join them. Safe to stop and run again.

  video_batch.py --html scene.html --duration 120 --out out/film [--part 5] [--time-limit 240] [--audio voice.wav]

Each finished part is kept in <out>-parts/ and never rendered twice. Exit 3 means "run the same command again".
Changing the scene or settings starts a fresh set of parts, so old and new frames are never mixed.
"""
import argparse, hashlib, os, pathlib, shutil, subprocess, sys, time

HERE = pathlib.Path(__file__).resolve().parent
RENDER = next((p for p in (HERE / "render_video.py", HERE / ".." / ".." / "wm-code-video" / "scripts" / "render_video.py") if p.is_file()), None)


def ff(*args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *map(str, args)], check=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--html", required=True)
    ap.add_argument("--duration", type=float, required=True)
    ap.add_argument("--out", required=True, help="output path without .mp4")
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=720)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--part", type=float, default=5, help="seconds per part")
    ap.add_argument("--time-limit", type=float, default=0, help="stop before this many seconds (0 = no limit)")
    ap.add_argument("--audio")
    a = ap.parse_args()
    if not RENDER:
        print("render_video.py not found: install the wm-code-video skill", file=sys.stderr)
        return 2
    total, size = round(a.duration * a.fps), max(1, round(a.part * a.fps))
    key = hashlib.sha256(pathlib.Path(a.html).read_bytes() + repr((total, size, a.width, a.height, a.fps)).encode()).hexdigest()[:10]
    parts = pathlib.Path(f"{a.out}-parts") / key
    parts.mkdir(parents=True, exist_ok=True)
    ranges = [(s, min(s + size, total)) for s in range(0, total, size)]
    began, slowest = time.time(), 0.0
    for n, (start, end) in enumerate(ranges):
        part = parts / f"part_{n:04d}.mp4"
        if part.exists():
            continue
        if a.time_limit and time.time() - began + slowest * 1.2 > a.time_limit:
            done = len(list(parts.glob("part_????.mp4")))
            print(f"PARTIAL: {done} of {len(ranges)} parts done. Run the same command again.")
            return 3
        t0, frames = time.time(), parts / f"frames_{n:04d}"
        cmd = [sys.executable, str(RENDER), "frames", "--html", a.html, "--out", str(frames), "--duration", str(a.duration),
               "--width", str(a.width), "--height", str(a.height), "--fps", str(a.fps), "--start", str(start), "--end", str(end)]
        if subprocess.run(cmd).returncode:
            print(f"part {n + 1} failed; finished parts are kept", file=sys.stderr)
            return 2
        tmp = parts / f"tmp_{n:04d}.mp4"
        ff("-framerate", a.fps, "-start_number", start, "-i", frames / "frame_%05d.jpg", "-frames:v", end - start,
           "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", "-c:v", "libx264", "-crf", 22, "-pix_fmt", "yuv420p", tmp)
        os.replace(tmp, part)  # only a complete part gets the final name
        shutil.rmtree(frames)
        slowest = max(slowest, time.time() - t0)
        print(f"part {n + 1}/{len(ranges)} done", flush=True)
    listing = parts / "list.txt"
    listing.write_text("".join(f"file 'part_{n:04d}.mp4'\n" for n in range(len(ranges))))
    audio = ["-i", a.audio, "-af", "apad", "-shortest", "-c:a", "aac"] if a.audio else []
    pathlib.Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    ff("-f", "concat", "-safe", 0, "-i", listing, *audio, "-c:v", "copy", "-movflags", "+faststart", a.out + ".mp4")
    print(f"ready: {a.out}.mp4 ({len(ranges)} parts joined)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
