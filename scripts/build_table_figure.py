#!/usr/bin/env python3
"""Rasterise Table 1 (average over the 10 RealCASSI-Benchmark scenes) from the paper.

The page shows the published table verbatim instead of a re-typed HTML copy, so the
per-scene numbers, the red/pink and blue/cyan best/second-best highlights, and the
caption all come straight from the paper. The table is vector content in the PDF, so
this is a fresh high-DPI rendering of that region, not a screenshot.

Usage:
    python scripts/build_table_figure.py --pdf assets/pdf/AAAI2027_RealCASSI_arxiv.pdf
                                        --out assets/images/table1.png --dpi 450

Requires PyMuPDF (`pip install pymupdf`).
"""
import argparse
from pathlib import Path

import pymupdf


def find_table_page(doc, needle="Reconstruction results of PSNR"):
    for page in doc:
        if needle in page.get_text():
            return page
    raise SystemExit(f"caption containing {needle!r} not found")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", required=True, type=Path)
    ap.add_argument("--out", default=Path("assets/images/table1.png"), type=Path)
    ap.add_argument("--dpi", type=int, default=450)
    ap.add_argument("--pad", type=float, default=3.0, help="padding in PDF points")
    args = ap.parse_args()

    doc = pymupdf.open(args.pdf)
    page = find_table_page(doc)
    tables = page.find_tables().tables
    if not tables:
        raise SystemExit("no table detected on the caption page")
    # Use the widest detected table on the page (the results table is full width).
    table = max(tables, key=lambda t: (t.bbox[2] - t.bbox[0]) * (t.bbox[3] - t.bbox[1]))
    x0, y0, x1, y1 = table.bbox
    p = args.pad
    clip = pymupdf.Rect(x0 - p, y0 - p, x1 + p, y1 + p) & page.rect

    pix = page.get_pixmap(clip=clip, dpi=args.dpi, colorspace=pymupdf.csRGB)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    pix.save(args.out)
    print(f"page {page.number + 1}, table rows={table.row_count} cols={table.col_count}")
    print(f"clip={tuple(round(v, 1) for v in clip)} -> {args.out} "
          f"({pix.width}x{pix.height}, {args.out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
