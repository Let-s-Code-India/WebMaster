#!/usr/bin/env python3
"""Create responsive image variants, a tiny blur-up placeholder and ready-to-paste <picture> markup (needs Pillow).

  python3 make_responsive.py hero.jpg --out public/img --widths 480,768,1200,1600 --formats webp,jpeg --sizes "100vw" --alt "Harbour at dawn"
  python3 make_responsive.py logo.png --out public/img --widths 160,320 --formats webp,png

Never upscales. Writes <name>-<width>.<ext> files, <name>.picture.html and <name>.json (dimensions, srcset, LQIP data URI).
AVIF is produced only when your Pillow build supports it (checked at runtime).
"""
import argparse, base64, io, json, os, sys


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src")
    ap.add_argument("--out", default="img")
    ap.add_argument("--widths", default="480,768,1200,1600")
    ap.add_argument("--formats", default="webp,jpeg", help="comma list from webp,jpeg,png,avif")
    ap.add_argument("--quality", type=int, default=80)
    ap.add_argument("--sizes", default="100vw")
    ap.add_argument("--alt", default="")
    ap.add_argument("--lqip-width", type=int, default=24)
    a = ap.parse_args()
    from PIL import Image, features
    im = Image.open(a.src)
    im.load()
    has_alpha = im.mode in ("RGBA", "LA") or "transparency" in im.info
    base = os.path.splitext(os.path.basename(a.src))[0]
    os.makedirs(a.out, exist_ok=True)
    W, H = im.size
    widths = sorted({w for w in (int(x) for x in a.widths.split(",")) if w <= W} | ({W} if W < max(int(x) for x in a.widths.split(",")) else set()))
    fmts = [f.strip().lower() for f in a.formats.split(",")]
    skipped = []
    if "avif" in fmts and not features.check("avif"):
        fmts.remove("avif")
        skipped.append("avif (not supported by this Pillow build)")
    files = {f: [] for f in fmts}
    for f in fmts:
        for w in widths:
            h = round(H * w / W)
            r = im.resize((w, h), Image.LANCZOS)
            ext = "jpg" if f == "jpeg" else f
            path = os.path.join(a.out, f"{base}-{w}.{ext}")
            if f == "jpeg":
                r.convert("RGB").save(path, "JPEG", quality=a.quality, optimize=True, progressive=True)
            elif f == "png":
                r.save(path, "PNG", optimize=True)
            elif f == "webp":
                r.save(path, "WEBP", quality=a.quality, method=6)
            elif f == "avif":
                r.save(path, "AVIF", quality=a.quality)
            files[f].append((w, path, os.path.getsize(path)))
    lw = a.lqip_width
    lq = im.convert("RGB").resize((lw, max(1, round(H * lw / W))), Image.LANCZOS)
    buf = io.BytesIO()
    lq.save(buf, "JPEG", quality=40)
    lqip = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    mime = {"webp": "image/webp", "jpeg": "image/jpeg", "png": "image/png", "avif": "image/avif"}
    srcset = {f: ", ".join(f"{os.path.relpath(p, a.out)} {w}w" for w, p, _ in files[f]) for f in fmts}
    order = [f for f in ("avif", "webp") if f in fmts]
    fallback = "jpeg" if "jpeg" in fmts else ("png" if "png" in fmts else fmts[-1])
    sources = "\n".join(f'  <source type="{mime[f]}" srcset="{srcset[f]}" sizes="{a.sizes}">' for f in order)
    mid = files[fallback][min(len(files[fallback]) - 1, 2)]
    html = (f"<picture>\n{sources}\n  <img src=\"{os.path.relpath(mid[1], a.out)}\" srcset=\"{srcset[fallback]}\" sizes=\"{a.sizes}\" "
            f"width=\"{W}\" height=\"{H}\" alt=\"{a.alt}\" loading=\"lazy\" decoding=\"async\" style=\"background:center/cover url({lqip})\">\n</picture>\n")
    open(os.path.join(a.out, f"{base}.picture.html"), "w").write(html)
    json.dump({"width": W, "height": H, "has_alpha": has_alpha, "srcset": srcset, "lqip": lqip, "skipped": skipped,
               "sizes_bytes": {f: [(w, s) for w, _, s in files[f]] for f in fmts}}, open(os.path.join(a.out, f"{base}.json"), "w"), indent=1)
    for f in fmts:
        print(f"{f:<5}", ", ".join(f"{w}px {s / 1024:.0f}KB" for w, _, s in files[f]))
    print(f"LQIP {len(lqip)} bytes inline; markup -> {os.path.join(a.out, base + '.picture.html')}" + (f"; skipped: {', '.join(skipped)}" if skipped else ""))
    print("Note: keep the above-the-fold (LCP) image eager: remove loading=lazy and add fetchpriority=\"high\".")


if __name__ == "__main__":
    sys.exit(main())
