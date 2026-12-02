#!/usr/bin/env python3
"""Checks for generated figure assets.

Usage:
    python3 scripts/check_assets.py                 # check the core figure set
    python3 scripts/check_assets.py teaser.png      # check one file
    python3 scripts/check_assets.py --sliders       # every slider pair is equal-size

Exits 1 with a FAIL line if any check fails.
"""
import sys
from pathlib import Path
from PIL import Image

IMG = Path(__file__).resolve().parent.parent / "assets" / "images"

CORE = [
    "teaser.png", "pipeline.png", "net_full.png", "bench_cmp.png",
    "eq_pipelines.png", "table1.png",
]

SLIDER_PAIRS = [
    (f"real_s{k}_{m}.webp", f"real_s{k}_ours.webp")
    for k, m in [(1, "tsanet"), (2, "ssr"), (3, "dauhst"), (4, "padut"), (5, "psrsci")]
] + [(f"bench_s{i}_existing.png", f"bench_s{i}_ours.png") for i in range(10)]


def _nonwhite_ratio(im):
    """Fraction of non-white pixels, measured on a 240px thumbnail (fast)."""
    t = im.copy()
    t.thumbnail((240, 240))
    px = t.load()
    n = tot = 0
    for y in range(t.height):
        for x in range(t.width):
            r, g, b = px[x, y][:3]
            tot += 1
            if min(r, g, b) < 250:
                n += 1
    return n / tot if tot else 0.0


def size(name):
    p = IMG / name
    if not p.exists():
        return None
    with Image.open(p) as im:
        return im.size


def check(name, min_w=800, min_h=200, min_nw=0.15):
    p = IMG / name
    if not p.is_file() or p.stat().st_size == 0:
        print(f"FAIL: missing {p}")
        return False
    with Image.open(p) as im:
        w, h = im.size
        nw = _nonwhite_ratio(im.convert("RGB"))
    if name.startswith("eq_"):
        min_nw = 0.05  # equation images are mostly white by nature
    if name.startswith("table"):
        min_nw = 0.02  # a table is thin text on white; blankness is not the risk
    problems = []
    if w < min_w:
        problems.append(f"width {w} < {min_w}")
    if h < min_h:
        problems.append(f"height {h} < {min_h}")
    if nw < min_nw:
        problems.append(f"nonwhite {nw:.3f} < {min_nw} (mostly blank?)")
    if problems:
        print(f"FAIL: {name}: " + "; ".join(problems))
        return False
    print(f"PASS: {name} {w}x{h} nonwhite={nw:.2f}")
    return True


def check_sliders():
    ok = True
    for a, b in SLIDER_PAIRS:
        sa, sb = size(a), size(b)
        if not sa or not sb:
            print(f"FAIL: slider pair missing: {a if not sa else b}")
            ok = False
        elif sa != sb:
            print(f"FAIL: {a} {sa} != {b} {sb}")
            ok = False
        else:
            print(f"PASS: {a} == {b} {sa}")
    if ok:
        print(f"PASS: {len(SLIDER_PAIRS)} slider pairs aligned")
    return ok


def main(argv):
    if "--sliders" in argv:
        return 0 if check_sliders() else 1
    names = [a for a in argv[1:] if not a.startswith("-")] or CORE
    ok = all([check(n) for n in names])
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))