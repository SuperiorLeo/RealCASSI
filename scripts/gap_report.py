#!/usr/bin/env python3
"""Find vertical whitespace that is too large in a full-page screenshot.

A row counts as blank when at least 99.5% of its pixels are near-white, so gaps that
span the whole page width are reported while gaps that merely straddle a figure are
not. Use it after changing section padding to keep the page's vertical rhythm honest:

    python scripts/gap_report.py .cache/shots/desktop.png --min 40

Run `scripts/check_page.mjs` first to refresh the screenshot.
"""
import argparse

import numpy as np
from PIL import Image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--min", type=int, default=40, help="shortest run to report, px")
    ap.add_argument("--top", type=int, default=15, help="how many runs to list")
    ap.add_argument("--threshold", type=int, default=246, help="near-white cutoff")
    args = ap.parse_args()

    im = Image.open(args.image).convert("L")
    a = np.asarray(im, dtype=np.uint8)
    blank = (a > args.threshold).mean(axis=1) >= 0.995

    runs, start = [], None
    for y, b in enumerate(blank):
        if b and start is None:
            start = y
        elif not b and start is not None:
            runs.append((start, y - start))
            start = None
    if start is not None:
        runs.append((start, len(blank) - start))

    runs = sorted((r for r in runs if r[1] >= args.min), key=lambda r: -r[1])
    print(f"{im.width}x{im.height}: {len(runs)} blank runs >= {args.min}px")
    for y, h in runs[: args.top]:
        print(f"  y={y:6d}  height={h:4d}px")


if __name__ == "__main__":
    main()
