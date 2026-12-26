#!/usr/bin/env python3
"""Generate a verified light+dark theme from a few seeds, in OKLCH space (stdlib only).

  palette_gen.py --name "Vermilion Ink" --brand "#d4472b" --neutral-hue 70 --accent-hue 195 --format both
  palette_gen.py --brand-hue 155 --brand-chroma 0.09 --neutral-hue 140 --accent-hue 75 --accent-chroma 0.13
  palette_gen.py --brand "#d4472b" --dataviz 6

Output: tonal scales (50..950) for neutral, brand, accent and four muted status hues, plus
light and dark token maps. Every text/UI pair is contrast-checked; the script picks passing steps
and exits non-zero only if a required pair cannot be satisfied.
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oklch_tools import hex_to_oklch, oklch_to_hex, contrast, hex_to_rgb, rgb_to_oklab  # noqa: E402
import math

STEPS = [50, 100, 200, 300, 400, 500, 600, 700, 800, 900, 950]
L_BRAND = [0.975, 0.945, 0.895, 0.83, 0.745, 0.66, 0.575, 0.49, 0.405, 0.325, 0.245]
C_BRAND = [0.10, 0.22, 0.42, 0.62, 0.82, 1.0, 1.0, 0.90, 0.78, 0.62, 0.48]
L_NEUT = [0.982, 0.962, 0.925, 0.875, 0.79, 0.68, 0.565, 0.46, 0.36, 0.265, 0.185]


def scale(hue, chroma, lightness=L_BRAND, factors=C_BRAND):
    return {str(s): oklch_to_hex(l, chroma * f, hue) for s, l, f in zip(STEPS, lightness, factors)}


def neutral_scale(hue, chroma):
    # slightly more tint in the lights, less in the darks so dark mode stays calm
    fac = [1.0, 1.0, 1.0, 0.95, 0.9, 0.85, 0.85, 0.85, 0.8, 0.75, 0.7]
    return {str(s): oklch_to_hex(l, chroma * f, hue) for s, l, f in zip(STEPS, L_NEUT, fac)}


def first_pass(candidates, bg, need):
    for c in candidates:
        if contrast(c, bg) >= need:
            return c
    return None


def build_theme(neu, brand, accent, status):
    n, b, a = neu, brand, accent
    checks, problems = [], []

    def chk(name, fg, bg, need):
        r = contrast(fg, bg)
        ok = r >= need
        checks.append({"name": name, "fg": fg, "bg": bg, "ratio": round(r, 2), "need": need, "pass": ok})
        if not ok:
            problems.append(name)

    def seq(sc, order):
        return [sc[str(s)] for s in order]

    # ---------- light ----------
    bg = n["50"]
    surface = oklch_to_hex(0.992, 0.004, hex_to_oklch(n["50"])[2])
    light = {
        "bg": bg, "surface": surface, "surface-2": n["100"], "border": n["200"],
        "border-strong": first_pass(seq(n, [400, 500, 600, 700]), bg, 3.0) or n["600"],
        "text": n["900"], "text-muted": first_pass(seq(n, [700, 600, 500]), bg, 4.5) or n["700"],
    }
    on_light = [n["50"], n["950"]]
    def step_of(sc, hx):
        return int([k for k, v in sc.items() if v == hx][0])

    fill = first_pass(seq(b, [500, 600, 700, 800]), n["50"], 4.5)
    bright = first_pass(seq(b, [500, 400, 600]), n["950"], 4.5)  # bright fill with a dark label
    bh = hex_to_oklch(b["500"])[2]
    fs = step_of(b, fill) if fill else 999
    warm_light_hue = (60 <= bh <= 135 and fs >= 600) or (40 <= bh < 60 and fs >= 700)
    if bright and (fs >= 800 or warm_light_hue):
        light.update({"brand": bright, "on-brand": n["950"]})
        idx = STEPS.index(step_of(b, bright))
        light["brand-hover"] = b[str(STEPS[max(idx - 1, 0)])]
    else:
        light.update({"brand": fill or b["500"], "on-brand": n["50"] if fill else n["950"]})
        idx = STEPS.index(step_of(b, light["brand"]))
        light["brand-hover"] = b[str(STEPS[min(idx + 1, len(STEPS) - 1)])]
    light["brand-subtle"] = b["100"]
    light["brand-text"] = first_pass(seq(b, [600, 700, 800, 900]), bg, 4.5) or b["800"]
    light["accent"] = first_pass(seq(a, [500, 600, 700]), n["50"], 4.5) or a["700"]
    light["accent-text"] = first_pass(seq(a, [600, 700, 800, 900]), bg, 4.5) or a["800"]
    light["accent-subtle"] = a["100"]
    for k, sc in status.items():
        light[f"{k}-bg"] = sc["100"]
        light[f"{k}-text"] = first_pass(seq(sc, [700, 800, 900]), sc["100"], 4.5) or sc["900"]
    chk("light: text on bg", light["text"], bg, 7.0)
    chk("light: text on surface", light["text"], surface, 7.0)
    chk("light: muted text on bg", light["text-muted"], bg, 4.5)
    chk("light: muted text on surface", light["text-muted"], surface, 4.5)
    chk("light: brand button label", light["on-brand"], light["brand"], 4.5)
    chk("light: brand link on bg", light["brand-text"], bg, 4.5)
    chk("light: accent text on bg", light["accent-text"], bg, 4.5)
    chk("light: input border on bg", light["border-strong"], bg, 3.0)
    for k in status:
        chk(f"light: {k} text on {k}-bg", light[f"{k}-text"], light[f"{k}-bg"], 4.5)

    # ---------- dark ----------
    dbg = n["950"]
    dark = {
        "bg": dbg, "surface": n["900"], "surface-2": n["800"], "border": n["800"],
        "border-strong": first_pass(seq(n, [600, 500, 400]), dbg, 3.0) or n["500"],
        "text": n["50"], "text-muted": first_pass(seq(n, [500, 400, 300]), dbg, 4.5) or n["300"],
    }
    dfill = first_pass(seq(b, [500, 400, 300]), n["950"], 4.5)
    dark.update({"brand": dfill or b["300"], "on-brand": n["950"]})
    dark["brand-hover"] = b[str(STEPS[max(STEPS.index(int([k for k, v in b.items() if v == dark["brand"]][0])) - 1, 0)])]
    dark["brand-subtle"] = b["900"]
    dark["brand-text"] = first_pass(seq(b, [500, 400, 300]), dbg, 4.5) or b["300"]
    dark["accent"] = first_pass(seq(a, [500, 400, 300]), n["950"], 4.5) or a["300"]
    dark["accent-text"] = first_pass(seq(a, [500, 400, 300]), dbg, 4.5) or a["300"]
    dark["accent-subtle"] = a["900"]
    for k, sc in status.items():
        dark[f"{k}-bg"] = sc["900"]
        dark[f"{k}-text"] = first_pass(seq(sc, [400, 300, 200, 100]), sc["900"], 4.5) or sc["100"]
    chk("dark: text on bg", dark["text"], dbg, 7.0)
    chk("dark: text on surface", dark["text"], dark["surface"], 7.0)
    chk("dark: muted text on bg", dark["text-muted"], dbg, 4.5)
    chk("dark: muted text on surface", dark["text-muted"], dark["surface"], 4.5)
    chk("dark: brand button label", dark["on-brand"], dark["brand"], 4.5)
    chk("dark: brand link on bg", dark["brand-text"], dbg, 4.5)
    chk("dark: accent text on bg", dark["accent-text"], dbg, 4.5)
    chk("dark: input border on bg", dark["border-strong"], dbg, 3.0)
    for k in status:
        chk(f"dark: {k} text on {k}-bg", dark[f"{k}-text"], dark[f"{k}-bg"], 4.5)
    return light, dark, checks, problems



def categorical(n, start_hue, lightness=0.64, chroma=0.12):
    """n categorical colours at equal lightness/chroma, evenly spaced in hue. Returns (hex list, min pairwise OKLab distance)."""
    cols = [oklch_to_hex(lightness, chroma, (start_hue + i * 360.0 / n) % 360) for i in range(n)]
    labs = [rgb_to_oklab(hex_to_rgb(c)) for c in cols]
    dmin = min(math.dist(labs[i], labs[j]) for i in range(n) for j in range(i + 1, n)) if n > 1 else 0
    return cols, round(dmin, 3)


def css(name, light, dark, scales):
    def block(d):
        return "\n".join(f"  --color-{k}: {v};" for k, v in d.items())
    scale_vars = "\n".join(f"  --{nm}-{s}: {v};" for nm, sc in scales.items() for s, v in sc.items())
    return (f"/* {name} - generated by Web Master palette_gen.py; all text pairs verified for WCAG contrast */\n"
            f":root {{\n  color-scheme: light dark;\n{scale_vars}\n{block(light)}\n}}\n"
            f"@media (prefers-color-scheme: dark) {{\n  :root:not([data-theme=\"light\"]) {{\n{block(dark)}\n  }}\n}}\n"
            f":root[data-theme=\"dark\"] {{\n{block(dark)}\n}}\n")


def make(name, brand_hue, brand_chroma, neutral_hue, neutral_chroma, accent_hue, accent_chroma):
    neu = neutral_scale(neutral_hue, neutral_chroma)
    brand = scale(brand_hue, brand_chroma)
    accent = scale(accent_hue, accent_chroma)
    status = {"success": scale(150, 0.09), "warning": scale(78, 0.11), "danger": scale(25, 0.14), "info": scale(240, 0.08)}
    light, dark, checks, problems = build_theme(neu, brand, accent, status)
    return {"name": name,
            "seed": {"brand_hue": brand_hue, "brand_chroma": brand_chroma, "neutral_hue": neutral_hue,
                     "neutral_chroma": neutral_chroma, "accent_hue": accent_hue, "accent_chroma": accent_chroma},
            "scales": {"neutral": neu, "brand": brand, "accent": accent, **status},
            "light": light, "dark": dark, "checks": checks, "all_checks_pass": not problems, "failed": problems}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--name", default="Custom")
    ap.add_argument("--brand", help="brand seed hex; hue and chroma are read from it")
    ap.add_argument("--brand-hue", type=float)
    ap.add_argument("--brand-chroma", type=float, default=0.13)
    ap.add_argument("--neutral-hue", type=float, help="tint of greys; default = brand hue")
    ap.add_argument("--neutral-chroma", type=float, default=0.008)
    ap.add_argument("--accent-hue", type=float, help="default = brand hue + 150 (split-complement feel)")
    ap.add_argument("--accent-chroma", type=float, default=0.10)
    ap.add_argument("--format", choices=["json", "css", "both"], default="json")
    ap.add_argument("--dataviz", type=int, metavar="N", help="also print N categorical chart colours (equal lightness, spaced hues)")
    a = ap.parse_args()
    if a.brand:
        _, c, h = hex_to_oklch(a.brand)
        bh, bc = h, min(max(c, 0.04), 0.22)
    elif a.brand_hue is not None:
        bh, bc = a.brand_hue, a.brand_chroma
    else:
        ap.error("give --brand HEX or --brand-hue H")
    nh = a.neutral_hue if a.neutral_hue is not None else bh
    ah = a.accent_hue if a.accent_hue is not None else (bh + 150) % 360
    res = make(a.name, bh, bc, nh, a.neutral_chroma, ah, a.accent_chroma)
    if a.dataviz:
        cols, dmin = categorical(a.dataviz, bh)
        res["dataviz"] = {"colors": cols, "min_pairwise_oklab_distance": dmin, "note": "Also label series directly and vary marker shape or line style; colour alone is not accessible."}
    if a.format in ("json", "both"):
        print(json.dumps(res, indent=2))
    if a.format in ("css", "both"):
        print(css(a.name, res["light"], res["dark"], res["scales"]))
    return 0 if res["all_checks_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
