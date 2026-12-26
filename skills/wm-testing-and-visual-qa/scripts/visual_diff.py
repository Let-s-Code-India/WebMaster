#!/usr/bin/env python3
"""Compare two screenshots numerically so you only look at an image when something really changed (Pillow).

  python3 visual_diff.py before.png after.png --out diff.png [--tolerance 12] [--max-diff-pct 0.5] [--json]

Reports the percentage of pixels that differ by more than --tolerance (0 to 255 per channel), the bounding boxes of changed
regions (merged into a few areas), and writes a highlighted diff image. Different sizes are reported as a layout change.
Exit code 1 when the difference exceeds --max-diff-pct or the sizes differ.
"""
import argparse, json, sys


def regions(mask, w, h, cell=32, min_cells=1):
    """Merge changed pixels into coarse boxes by gridding, then merging touching cells."""
    cols, rows = (w + cell - 1) // cell, (h + cell - 1) // cell
    grid = [[False] * cols for _ in range(rows)]
    px = mask.load()
    for y in range(h):
        for x in range(w):
            if px[x, y]:
                grid[y // cell][x // cell] = True
    seen, boxes = set(), []
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] and (r, c) not in seen:
                stack, cells = [(r, c)], []
                seen.add((r, c))
                while stack:
                    rr, cc = stack.pop(); cells.append((rr, cc))
                    for dr in (-1, 0, 1):
                        for dc in (-1, 0, 1):
                            nr, nc = rr + dr, cc + dc
                            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] and (nr, nc) not in seen:
                                seen.add((nr, nc)); stack.append((nr, nc))
                if len(cells) >= min_cells:
                    rs, cs = [x[0] for x in cells], [x[1] for x in cells]
                    boxes.append({"x": min(cs) * cell, "y": min(rs) * cell, "w": (max(cs) - min(cs) + 1) * cell, "h": (max(rs) - min(rs) + 1) * cell, "cells": len(cells)})
    return sorted(boxes, key=lambda b: -b["cells"])[:8]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("before")
    ap.add_argument("after")
    ap.add_argument("--out", default="diff.png")
    ap.add_argument("--tolerance", type=int, default=12)
    ap.add_argument("--max-diff-pct", type=float, default=0.5)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    from PIL import Image, ImageChops
    A, B = Image.open(a.before).convert("RGB"), Image.open(a.after).convert("RGB")
    if A.size != B.size:
        res = {"same_size": False, "before": A.size, "after": B.size, "diff_pct": 100.0, "regions": [], "verdict": "LAYOUT CHANGED (sizes differ)"}
        print(json.dumps(res) if a.json else f"{res['verdict']}: {A.size} vs {B.size}")
        return 1
    diff = ImageChops.difference(A, B)
    mask = diff.convert("L").point(lambda v: 255 if v > a.tolerance else 0)
    w, h = A.size
    changed = mask.histogram()[255]
    pct = 100.0 * changed / (w * h)
    boxes = regions(mask, w, h) if changed else []
    out = B.copy()
    red = Image.new("RGB", (w, h), (255, 40, 40))
    out = Image.composite(red, Image.blend(B, Image.new("RGB", (w, h), (255, 255, 255)), 0.65), mask)
    out.save(a.out)
    ok = pct <= a.max_diff_pct
    res = {"same_size": True, "size": [w, h], "diff_pct": round(pct, 3), "regions": boxes, "diff_image": a.out, "verdict": "OK" if ok else "CHECK"}
    if a.json:
        print(json.dumps(res, indent=2))
    else:
        print(f"{res['verdict']}: {pct:.3f}% of pixels differ (limit {a.max_diff_pct}%)")
        for b in boxes[:5]:
            print(f"  changed region x={b['x']} y={b['y']} w={b['w']} h={b['h']}")
        if changed:
            print(f"diff image: {a.out}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
