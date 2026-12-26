#!/usr/bin/env python3
"""Make ONE image from N evenly spaced frames of a video, so a whole clip can be reviewed with a single look.

  python3 contact_sheet.py clip.mp4 --out sheet.png [--frames 6] [--cols 3] [--tile-width 480]

Also prints the first-versus-last frame difference (0 means a seamless loop). Requires ffmpeg, ffprobe and Pillow.
"""
import argparse, json, os, subprocess, sys, tempfile


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--out", default="sheet.png")
    ap.add_argument("--frames", type=int, default=6)
    ap.add_argument("--cols", type=int, default=3)
    ap.add_argument("--tile-width", type=int, default=480)
    a = ap.parse_args()
    from PIL import Image, ImageChops, ImageStat
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", a.video], capture_output=True, text=True)
    dur = float(json.loads(r.stdout)["format"]["duration"])
    tmp = tempfile.mkdtemp()
    ims, times = [], []
    for i in range(a.frames):
        t = dur * (i + 0.5) / a.frames
        p = os.path.join(tmp, f"f{i}.png")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", a.video, "-frames:v", "1", p], check=True)
        im = Image.open(p).convert("RGB")
        h = round(im.height * a.tile_width / im.width)
        ims.append(im.resize((a.tile_width, h), Image.LANCZOS))
        times.append(t)
    rows = -(-a.frames // a.cols)
    th = ims[0].height
    sheet = Image.new("RGB", (a.cols * a.tile_width + (a.cols + 1) * 8, rows * th + (rows + 1) * 8), (40, 40, 40))
    for i, im in enumerate(ims):
        sheet.paste(im, (8 + (i % a.cols) * (a.tile_width + 8), 8 + (i // a.cols) * (th + 8)))
    sheet.save(a.out)
    first = os.path.join(tmp, "first.png"); last = os.path.join(tmp, "last.png")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a.video, "-frames:v", "1", first], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-sseof", "-0.1", "-i", a.video, "-update", "1", "-frames:v", "1", last], check=True)
    d = ImageStat.Stat(ImageChops.difference(Image.open(first).convert("RGB"), Image.open(last).convert("RGB"))).mean
    print(f"{a.out}: {a.frames} frames at {', '.join(f'{t:.1f}s' for t in times)}; first-vs-last mean difference {sum(d) / 3:.2f}/255")


if __name__ == "__main__":
    sys.exit(main())
