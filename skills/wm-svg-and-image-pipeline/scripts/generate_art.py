#!/usr/bin/env python3
"""Generate original, palette-driven SVG artwork from a seed (no dependencies, deterministic).

  python3 generate_art.py --style arcs   --palette vermilion-ink --mode light --seed 7  --out hero.svg
  python3 generate_art.py --style waves  --palette deep-sea-sand --mode dark  --seed 3  --width 1600 --height 900 --grain --out waves.svg
  python3 generate_art.py --style bars   --colors "#14120f,#3a2d24,#e56452,#f4ecde" --seed 11 --out bars.svg
  python3 generate_art.py --list

Styles: arcs (Bauhaus-like quarter circles), waves (layered bands), bars (ledger / skyline columns),
mosaic (grid of solids, splits and circles). The same seed always yields the same image. Colours come from a
curated palette id (wm-color-and-themes/assets/palettes.json when available) or an explicit --colors list.
Pipe the result through render_svg.py for PNG/WebP. Use --grain for a fine paper-like texture.
"""
import argparse, json, math, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PAL_CANDIDATES = [
    os.path.join(HERE, "..", "assets", "palettes.json"),
    os.path.join(HERE, "..", "..", "wm-color-and-themes", "assets", "palettes.json"),
]
BUILTIN = {"id": "builtin-ink", "light": {"bg": "#f6f1e8", "surface-2": "#e9e1d3", "brand": "#c94636", "accent": "#2e6c6b", "text": "#272522", "border": "#d6ccba"},
           "dark": {"bg": "#14120f", "surface-2": "#272522", "brand": "#e76250", "accent": "#5ba09f", "text": "#f4ecde", "border": "#3a342d"},
           "scales": {}}


def load_palette(pid, mode):
    pal = None
    for p in PAL_CANDIDATES:
        if os.path.exists(p):
            data = json.load(open(p))
            pal = next((x for x in data["palettes"] if x["id"] == pid), None)
            if pid and not pal:
                sys.exit(f"palette '{pid}' not found; use --list")
            if pal:
                break
    pal = pal or BUILTIN
    t = pal[mode]
    sc = pal.get("scales", {})
    neutral = sc.get("neutral", {})
    brand = sc.get("brand", {})
    # ordered colour set: backdrop, quiet, mid, brand, accent, ink
    return {"bg": t["bg"], "quiet": t.get("surface-2", t["bg"]), "line": t.get("border", t["bg"]),
            "mid": neutral.get("400", t["border"]), "brand": t["brand"], "accent": t["accent"], "ink": t["text"],
            "brand_soft": brand.get("200", t["brand"]), "brand_deep": brand.get("800", t["brand"]),
            "n_scale": [neutral.get(k, t["border"]) for k in ("100", "200", "300", "400", "500", "600", "700", "800", "900")] if neutral else [t["border"]]}


def lum(hexcolor):
    h = hexcolor.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4  # noqa: E731
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def quarter(cx, cy, r, dx, dy):
    sweep = 1 if dx * dy > 0 else 0
    return f"M{cx:.1f} {cy:.1f}L{cx + dx * r:.1f} {cy:.1f}A{r:.1f} {r:.1f} 0 0 {sweep} {cx:.1f} {cy + dy * r:.1f}Z"


def style_arcs(rng, W, H, c):
    rows = 4
    ty = H / rows
    cols = max(3, round(W / ty))
    tx = W / cols
    palette = [c["quiet"], c["brand"], c["accent"], c["ink"], c["brand_soft"], c["mid"]]
    out = [f'<rect width="{W}" height="{H}" fill="{c["bg"]}"/>']
    for j in range(rows):
        for i in range(cols):
            x, y = i * tx, j * ty
            base = rng.choice([c["bg"], c["quiet"], c["bg"], c["quiet"], c["brand_soft"]])
            out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{tx + 0.5:.1f}" height="{ty + 0.5:.1f}" fill="{base}"/>')
            fg = rng.choice([p for p in palette if p != base])
            kind = rng.choice(["quarter", "quarter", "half", "circle", "none", "ring"])
            dx, dy = rng.choice([-1, 1]), rng.choice([-1, 1])
            cx, cy = x + (0 if dx > 0 else tx), y + (0 if dy > 0 else ty)
            r = min(tx, ty)
            if kind == "quarter":
                out.append(f'<path d="{quarter(cx, cy, r, dx, dy)}" fill="{fg}"/>')
            elif kind == "half":
                if rng.random() < 0.5:
                    out.append(f'<path d="M{x:.1f} {y + ty:.1f}A{tx / 2:.1f} {tx / 2:.1f} 0 0 1 {x + tx:.1f} {y + ty:.1f}Z" fill="{fg}"/>')
                else:
                    out.append(f'<path d="M{x:.1f} {y:.1f}A{tx / 2:.1f} {tx / 2:.1f} 0 0 0 {x + tx:.1f} {y:.1f}Z" fill="{fg}"/>')
            elif kind == "circle":
                out.append(f'<circle cx="{x + tx / 2:.1f}" cy="{y + ty / 2:.1f}" r="{r * 0.32:.1f}" fill="{fg}"/>')
            elif kind == "ring":
                out.append(f'<circle cx="{x + tx / 2:.1f}" cy="{y + ty / 2:.1f}" r="{r * 0.34:.1f}" fill="none" stroke="{fg}" stroke-width="{r * 0.08:.1f}"/>')
    return "\n".join(out)


def style_waves(rng, W, H, c):
    bands = rng.randint(6, 9)
    bgl = lum(c["bg"])
    pool = {c["quiet"], c["line"], c["mid"], c["ink"], *c["n_scale"]}
    pool.discard(c["bg"])
    neutrals = sorted(pool, key=lambda col: abs(lum(col) - bgl))
    n_neutral = bands - 2
    picks = [neutrals[round(i * (len(neutrals) - 1) / max(1, n_neutral - 1))] for i in range(n_neutral)]
    cols = picks[:-1] + [c["brand"], c["brand_deep"]] + picks[-1:]
    out = [f'<rect width="{W}" height="{H}" fill="{c["bg"]}"/>']
    for b in range(bands):
        base = H * (0.25 + 0.75 * b / bands)
        amp = H * rng.uniform(0.03, 0.09)
        k = rng.uniform(1.2, 3.2) * 2 * math.pi / W
        ph = rng.uniform(0, 2 * math.pi)
        k2, ph2, a2 = k * rng.uniform(1.8, 2.6), rng.uniform(0, 6.28), amp * 0.35
        pts = []
        steps = 80
        for st in range(steps + 1):
            x = W * st / steps
            y = base + amp * math.sin(k * x + ph) + a2 * math.sin(k2 * x + ph2)
            pts.append(f"{x:.1f} {y:.1f}")
        out.append(f'<path d="M0 {H}L' + "L".join(pts) + f'L{W} {H}Z" fill="{cols[b]}"/>')
    sun_r = H * rng.uniform(0.07, 0.12)
    out.append(f'<circle cx="{W * rng.uniform(0.62, 0.82):.1f}" cy="{H * rng.uniform(0.14, 0.26):.1f}" r="{sun_r:.1f}" fill="{c["accent"]}"/>')
    return "\n".join(out)


def style_bars(rng, W, H, c):
    n = rng.randint(22, 34)
    bw = W / n
    out = [f'<rect width="{W}" height="{H}" fill="{c["bg"]}"/>']
    h = rng.uniform(0.45, 0.7)
    tones = [c["mid"], c["ink"], c["n_scale"][min(5, len(c["n_scale"]) - 1)], c["brand"], c["accent"]]
    for i in range(n):
        h = min(0.92, max(0.15, h + rng.uniform(-0.16, 0.16)))
        bh = H * h
        fill = rng.choices(tones, weights=[3, 3, 2, 1.6, 1.1])[0]
        gap = bw * 0.14
        out.append(f'<rect x="{i * bw + gap / 2:.1f}" y="{H - bh:.1f}" width="{bw - gap:.1f}" height="{bh:.1f}" fill="{fill}"/>')
        if fill in (c["brand"], c["accent"]) and rng.random() < 0.7:
            out.append(f'<circle cx="{i * bw + bw / 2:.1f}" cy="{H - bh - bw * 0.45:.1f}" r="{bw * 0.3:.1f}" fill="{fill}"/>')
    out.append(f'<rect x="0" y="{H - 3}" width="{W}" height="3" fill="{c["ink"]}"/>')
    return "\n".join(out)


def style_mosaic(rng, W, H, c):
    rows = 6
    ty = H / rows
    cols = max(4, round(W / ty))
    tx = W / cols
    pal = [c["bg"], c["quiet"], c["line"], c["mid"], c["brand"], c["accent"], c["ink"], c["brand_soft"]]
    out = [f'<rect width="{W}" height="{H}" fill="{c["bg"]}"/>']
    for j in range(rows):
        for i in range(cols):
            x, y = i * tx, j * ty
            a, b = rng.sample(pal, 2)
            kind = rng.choice(["solid", "diag", "diag", "circle", "stripe"])
            base = f'<rect x="{x:.1f}" y="{y:.1f}" width="{tx + .5:.1f}" height="{ty + .5:.1f}" fill="{a}"/>'
            if kind == "solid":
                out.append(base)
            elif kind == "diag":
                out.append(base)
                if rng.random() < .5:
                    out.append(f'<path d="M{x:.1f} {y:.1f}L{x + tx:.1f} {y:.1f}L{x:.1f} {y + ty:.1f}Z" fill="{b}"/>')
                else:
                    out.append(f'<path d="M{x + tx:.1f} {y:.1f}L{x + tx:.1f} {y + ty:.1f}L{x:.1f} {y + ty:.1f}Z" fill="{b}"/>')
            elif kind == "circle":
                out.append(base + f'<circle cx="{x + tx / 2:.1f}" cy="{y + ty / 2:.1f}" r="{min(tx, ty) * .3:.1f}" fill="{b}"/>')
            else:
                out.append(base + f'<rect x="{x:.1f}" y="{y + ty * .4:.1f}" width="{tx + .5:.1f}" height="{ty * .2:.1f}" fill="{b}"/>')
    return "\n".join(out)


STYLES = {"arcs": style_arcs, "waves": style_waves, "bars": style_bars, "mosaic": style_mosaic}
GRAIN = ('<defs><filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed="{seed}" stitchTiles="stitch"/>'
         '<feColorMatrix type="saturate" values="0"/><feComponentTransfer><feFuncA type="table" tableValues="0 0.10"/></feComponentTransfer></filter></defs>'
         '<rect width="{w}" height="{h}" filter="url(#grain)" style="mix-blend-mode:multiply"/>')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--style", choices=list(STYLES))
    ap.add_argument("--palette", default=None)
    ap.add_argument("--mode", choices=["light", "dark"], default="light")
    ap.add_argument("--colors", help="comma list: bg,quiet,mid,brand,accent,ink (overrides --palette)")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--width", type=int, default=1600)
    ap.add_argument("--height", type=int, default=900)
    ap.add_argument("--grain", action="store_true")
    ap.add_argument("--title", default="")
    ap.add_argument("--out")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    if a.list:
        for p in PAL_CANDIDATES:
            if os.path.exists(p):
                print("palettes:", ", ".join(x["id"] for x in json.load(open(p))["palettes"]))
                break
        print("styles:", ", ".join(STYLES))
        return 0
    if not a.style:
        ap.error("--style required")
    if a.colors:
        bg, quiet, mid, brand, accent, ink = [x.strip() for x in a.colors.split(",")]
        c = {"bg": bg, "quiet": quiet, "line": quiet, "mid": mid, "brand": brand, "accent": accent, "ink": ink, "brand_soft": quiet, "brand_deep": ink, "n_scale": [quiet, mid]}
    else:
        c = load_palette(a.palette, a.mode)
    rng = random.Random(a.seed)
    body = STYLES[a.style](rng, a.width, a.height, c)
    if a.grain:
        body += "\n" + GRAIN.format(seed=a.seed, w=a.width, h=a.height)
    title = f"<title>{a.title}</title>" if a.title else ""
    role = 'role="img"' if a.title else 'aria-hidden="true"'
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {a.width} {a.height}" width="{a.width}" height="{a.height}" {role}>{title}\n{body}\n</svg>\n'
    if a.out:
        open(a.out, "w").write(svg)
        print(f"{a.out}: {a.style}, seed {a.seed}, {len(svg) / 1024:.0f} KB")
    else:
        sys.stdout.write(svg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
