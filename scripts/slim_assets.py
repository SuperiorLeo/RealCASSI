#!/usr/bin/env python3
"""Shrink the PDF-derived figures to a web-friendly size.

`build_assets.py` rasterises the paper figures at up to 300 dpi, which is right for
archival but far more than a browser needs: the largest figure was ~10 MB. This
script caps the pixel width (default 2200, i.e. ~2x a 1080 px column) and rewrites
the PNG in place, so the page stays quick to load without visible softening.

Only the figures that came from the paper PDFs are touched; the native
`real_s*.webp` tiles are produced by `build_real_assets.py`.

Usage:
    python scripts/slim_assets.py [--max-width 2200] [--dry-run]
"""
import argparse
from pathlib import Path

from PIL import Image

IMG = Path(__file__).resolve().parent.parent / "assets" / "images"

# Rasterised from the paper PDF / generated equations, plus the benchmark tiles.
PDF_FIGURES = [
    "teaser.png",
    "pipeline.png",
    "net_full.png",
    "eq_pipelines.png",
    "bench_cmp.png",
    "res_real.png",
]
BENCH = [f"bench_s{i}_{k}.png" for i in range(10) for k in ("existing", "ours")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-width", type=int, default=2200)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    total_before = total_after = 0
    for name in PDF_FIGURES + BENCH:
        p = IMG / name
        if not p.exists():
            print(f"MISSING {name}")
            continue
        before = p.stat().st_size
        total_before += before
        with Image.open(p) as im:
            im.load()
            if im.width <= args.max_width:
                print(f"SKIP  {name:26s} {im.width}x{im.height} {before // 1024:6d} KB (already small)")
                total_after += before
                continue
            ratio = args.max_width / im.width
            size = (args.max_width, max(1, round(im.height * ratio)))
            small = im.convert("RGB").resize(size, Image.LANCZOS)
        if not args.dry_run:
            small.save(p, optimize=True)
            after = p.stat().st_size
        else:
            after = before
        total_after += after
        print(f"SHRINK {name:26s} {im.width}x{im.height} -> {size[0]}x{size[1]}  "
              f"{before // 1024:6d} -> {after // 1024:6d} KB")

    print(f"total {total_before / 1e6:.1f} MB -> {total_after / 1e6:.1f} MB"
          + (" (dry run)" if args.dry_run else ""))


if __name__ == "__main__":
    main()
