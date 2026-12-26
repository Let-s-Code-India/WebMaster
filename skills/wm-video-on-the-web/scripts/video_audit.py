#!/usr/bin/env python3
"""Audit a video file for web delivery (hero loops, background video, short product clips).

  python3 video_audit.py clip.mp4 [--max-mb 4] [--max-seconds 15] [--max-fps 30] [--allow-audio]

Checks: codec/pixel format compatibility, faststart (moov before mdat), size, duration, fps,
resolution/bitrate sanity, audio track on muted background video, seam similarity of first/last frame (loop quality).
Needs ffprobe/ffmpeg on PATH. Exit code 1 on any FAIL.
"""
import argparse, json, os, struct, subprocess, sys, tempfile


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", path],
                       capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("ffprobe failed: " + r.stderr[:200])
    return json.loads(r.stdout)


def moov_before_mdat(path):
    """Walk top-level MP4 boxes; True if 'moov' appears before 'mdat'."""
    seen = []
    with open(path, "rb") as f:
        size_total = os.path.getsize(path)
        pos = 0
        while pos < size_total and len(seen) < 12:
            f.seek(pos)
            hdr = f.read(8)
            if len(hdr) < 8:
                break
            size, typ = struct.unpack(">I4s", hdr)
            typ = typ.decode("latin1")
            if size == 1:
                size = struct.unpack(">Q", f.read(8))[0]
            elif size == 0:
                size = size_total - pos
            seen.append(typ)
            if typ in ("moov", "mdat"):
                return typ == "moov"
            if size < 8:
                break
            pos += size
    return None


def seam_diff(path, duration):
    """Mean absolute difference between first and last frame (0-255 scale, grayscale 64x36)."""
    try:
        with tempfile.TemporaryDirectory() as d:
            a, b = os.path.join(d, "a.gray"), os.path.join(d, "b.gray")
            vf = "scale=64:36,format=gray"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-vf", vf, "-frames:v", "1", "-f", "rawvideo", a], check=True)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-sseof", "-0.2", "-i", path, "-vf", vf, "-update", "1", "-f", "rawvideo", b], check=True)
            da, db = open(a, "rb").read(), open(b, "rb").read()
            n = min(len(da), len(db))
            return sum(abs(da[i] - db[i]) for i in range(n)) / max(n, 1)
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--max-mb", type=float, default=4.0)
    ap.add_argument("--max-seconds", type=float, default=15.0)
    ap.add_argument("--max-fps", type=float, default=30.0)
    ap.add_argument("--allow-audio", action="store_true")
    a = ap.parse_args()
    info = probe(a.file)
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    au = [s for s in info["streams"] if s["codec_type"] == "audio"]
    if not v:
        sys.exit("no video stream")
    size_mb = os.path.getsize(a.file) / 1024 / 1024
    dur = float(info["format"].get("duration", 0))
    num, den = (v.get("avg_frame_rate", "0/1").split("/") + ["1"])[:2]
    fps = float(num) / float(den) if float(den) else 0
    w, h = v["width"], v["height"]
    rows = []

    def row(level, name, msg, fix=""):
        rows.append((level, name, msg, fix))

    ext = os.path.splitext(a.file)[1].lower()
    codec = v["codec_name"]
    row("PASS" if codec in ("h264", "vp9", "av1", "vp8") else "FAIL", "codec", f"{codec}", "Re-encode to H.264 (mp4) and optionally VP9/AV1 (webm).")
    row("PASS" if v.get("pix_fmt") in ("yuv420p", "yuv420p10le") else "WARN", "pixel format", v.get("pix_fmt", "?"), "Use -pix_fmt yuv420p for Safari/iOS compatibility.")
    if ext in (".mp4", ".m4v", ".mov"):
        fs = moov_before_mdat(a.file)
        row("PASS" if fs else "FAIL", "faststart", "moov before mdat" if fs else "moov at end: playback waits for full download",
            "ffmpeg -i in.mp4 -c copy -movflags +faststart out.mp4")
    row("PASS" if size_mb <= a.max_mb else "WARN", "size", f"{size_mb:.2f} MB (budget {a.max_mb} MB)", "Raise CRF (22 -> 26), lower resolution, trim duration, or drop fps to 24.")
    row("PASS" if dur <= a.max_seconds else "WARN", "duration", f"{dur:.1f}s (budget {a.max_seconds}s)", "Background/hero loops should be short; use a poster + play-on-demand for longer media.")
    row("PASS" if fps <= a.max_fps + 0.5 else "WARN", "fps", f"{fps:.1f}", "24-30 fps is enough for UI/hero loops.")
    row("PASS" if w % 2 == 0 and h % 2 == 0 else "FAIL", "even dimensions", f"{w}x{h}", "H.264 needs even width/height: scale=trunc(iw/2)*2:trunc(ih/2)*2")
    bitrate = int(info["format"].get("bit_rate", 0)) / 1000
    row("PASS" if bitrate <= 2500 or w > 1280 else "WARN", "bitrate", f"{bitrate:.0f} kbps at {w}x{h}", "Hero loops at 720p rarely need more than ~2 Mbps; raise CRF.")
    if au and not a.allow_audio:
        row("WARN", "audio track", f"{len(au)} audio stream(s) present", "Background video is muted: strip with -an to save bytes and avoid autoplay issues.")
    else:
        row("PASS", "audio track", "none" if not au else "allowed", "")
    sd = seam_diff(a.file, dur)
    if sd is not None:
        row("PASS" if sd < 6 else "WARN", "loop seam", f"first/last frame mean diff {sd:.1f}/255", "If it should loop seamlessly, make the scene periodic: state(t) == state(t + DURATION).")
    worst = 0
    for lvl, name, msg, fix in rows:
        print(f"{lvl:<5} {name:<16} {msg}" + (f"\n        fix: {fix}" if lvl != "PASS" and fix else ""))
        worst = max(worst, {"PASS": 0, "WARN": 1, "FAIL": 2}[lvl])
    print("\nResult:", ["PASS", "PASS WITH WARNINGS", "FAIL"][worst])
    return 1 if worst == 2 else 0


if __name__ == "__main__":
    sys.exit(main())
