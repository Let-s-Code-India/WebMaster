#!/usr/bin/env python3
"""WCAG 2.x contrast checker.

  contrast.py "#1b1a17" "#f6f2ea"                 # one pair
  contrast.py --pairs pairs.json                    # [{"name":"body","fg":"#..","bg":"#..","min":4.5}, ...]
Exit code 1 if any pair misses its minimum (default 4.5; use 3 for large text and UI boundaries).
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oklch_tools import contrast, grade  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fg", nargs="?")
    ap.add_argument("bg", nargs="?")
    ap.add_argument("--min", type=float, default=4.5)
    ap.add_argument("--pairs")
    a = ap.parse_args()
    pairs = []
    if a.pairs:
        with open(a.pairs) as f:
            pairs = json.load(f)
    elif a.fg and a.bg:
        pairs = [{"name": "pair", "fg": a.fg, "bg": a.bg, "min": a.min}]
    else:
        ap.error("give FG BG or --pairs FILE")
    bad = 0
    for p in pairs:
        r = contrast(p["fg"], p["bg"])
        need = p.get("min", 4.5)
        ok = r >= need
        bad += (not ok)
        g = grade(r)
        print(f"{'PASS' if ok else 'FAIL'}  {p.get('name', 'pair'):<22} {p['fg']} on {p['bg']}  ratio {r:5.2f}  (need {need})  AAA:{g['AAA']} AA:{g['AA']} large/UI:{g['AA_large_or_ui']}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
