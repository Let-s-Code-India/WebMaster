"""OKLab/OKLCH + WCAG helpers. Python 3.8+, standard library only."""
import math


def hex_to_rgb(h):
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        raise ValueError(f"invalid hex colour: {h!r}")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def rgb_to_hex(rgb):
    return "#" + "".join(f"{max(0, min(255, round(c * 255))):02x}" for c in rgb)


def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _gam(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * (c ** (1 / 2.4)) - 0.055


def rgb_to_oklab(rgb):
    r, g, b = (_lin(c) for c in rgb)
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l_, m_, s_ = (max(x, 0.0) ** (1 / 3) for x in (l, m, s))
    return (0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_,
            1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_,
            0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_)


def oklab_to_linear(L, a, b):
    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    return (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
            -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)


def hex_to_oklch(h):
    L, a, b = rgb_to_oklab(hex_to_rgb(h))
    C = math.hypot(a, b)
    hue = math.degrees(math.atan2(b, a)) % 360 if C > 1e-4 else 0.0
    return L, C, hue


def _in_gamut(lin, eps=1e-4):
    return all(-eps <= c <= 1 + eps for c in lin)


def oklch_to_hex(L, C, h):
    """Convert OKLCH to sRGB hex. If out of gamut, reduce chroma (keeps lightness and hue)."""
    L = max(0.0, min(1.0, L))
    hr = math.radians(h)

    def lin_for(c):
        return oklab_to_linear(L, c * math.cos(hr), c * math.sin(hr))

    lin = lin_for(C)
    if not _in_gamut(lin):
        lo, hi = 0.0, C
        for _ in range(28):
            mid = (lo + hi) / 2
            if _in_gamut(lin_for(mid)):
                lo = mid
            else:
                hi = mid
        lin = lin_for(lo)
    rgb = tuple(_gam(max(0.0, min(1.0, c))) for c in lin)
    return rgb_to_hex(rgb)


def rel_luminance(hex_color):
    r, g, b = (_lin(c) for c in hex_to_rgb(hex_color))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(fg, bg):
    l1, l2 = rel_luminance(fg), rel_luminance(bg)
    if l1 < l2:
        l1, l2 = l2, l1
    return (l1 + 0.05) / (l2 + 0.05)


def grade(ratio):
    return {"AAA": ratio >= 7.0, "AA": ratio >= 4.5, "AA_large_or_ui": ratio >= 3.0}
