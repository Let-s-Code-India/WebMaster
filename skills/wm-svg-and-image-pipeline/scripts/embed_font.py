#!/usr/bin/env python3
"""Embed WOFF2 fonts into an SVG as base64 @font-face so text renders identically everywhere (browsers, renderers, email).

  python3 embed_font.py in.svg out.svg --font "Fraunces=fonts/fraunces-700.woff2:700:normal" --font "Instrument Sans=fonts/instrument-400.woff2:400:normal"

Format of --font: FAMILY=PATH[:WEIGHT[:STYLE]]. Subset fonts first (latin only) to keep the file small.
Check licences: embedding is allowed for most open fonts (SIL OFL) but confirm for each family.
"""
import argparse, base64, os, re, sys


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--font", action="append", required=True)
    a = ap.parse_args()
    svg = open(a.src, encoding="utf-8").read()
    faces = []
    for spec in a.font:
        fam, rest = spec.split("=", 1)
        parts = rest.split(":")
        path, weight, style = parts[0], (parts[1] if len(parts) > 1 else "400"), (parts[2] if len(parts) > 2 else "normal")
        data = base64.b64encode(open(path, "rb").read()).decode()
        faces.append(f"@font-face{{font-family:'{fam}';src:url(data:font/woff2;base64,{data}) format('woff2');font-weight:{weight};font-style:{style};font-display:block}}")
    block = f"<defs><style>{''.join(faces)}</style></defs>"
    m = re.search(r"<svg\b[^>]*>", svg)
    if not m:
        sys.exit("no <svg> element found")
    out = svg[:m.end()] + block + svg[m.end():]
    open(a.dst, "w", encoding="utf-8").write(out)
    print(f"{a.dst}: {len(faces)} font face(s), {os.path.getsize(a.dst) / 1024:.0f} KB")


if __name__ == "__main__":
    sys.exit(main())
