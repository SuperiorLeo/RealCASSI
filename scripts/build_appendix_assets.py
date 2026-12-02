#!/usr/bin/env python3
"""Render the supplementary single-wavelength figures for the page's tab viewer.

The paper's supplement compares every method at seven bands (453.5–481.5 nm) for
four synthetic scenes (`Sup_vis_eccv_smu_l_1–4`) and four real scenes
(`Sup_vis_eccv_toy_1–4`). Each PDF is one page per scene, so the page shows one at a
time instead of loading eight large PNGs.

Usage:
    python scripts/build_appendix_assets.py --figdir <.../AAAI2027_RealCASSI_arxiv/Fig> \
                                            --out assets/images [--width 1500]

Requires PyMuPDF (`pip install pymupdf`) and Pillow.
"""
import argparse
from pathlib import Path

import pymupdf
from PIL import Image

GROUPS = {
    "simu": "Sup_vis_eccv_smu_l_{k}.pdf",
    "real": "Sup_vis_eccv_toy_{k}.pdf",
}
SCENES = range(1, 5)


def content_rect(page, pad=2.0):
    """Tight bounding box of the non-white content, in PDF points."""
    pix = page.get_pixmap(dpi=72, colorspace=pymupdf.csRGB)
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    bb = im.convert("L").point(lambda v: 255 if v < 250 else 0).getbbox()
    if not bb:
        return page.rect
    rect = pymupdf.Rect(bb[0] - pad, bb[1] - pad, bb[2] + pad, bb[3] + pad)
    return rect & page.rect


def render(pdf, out, width, quality):
    doc = pymupdf.open(pdf)
    page = doc[0]
    rect = content_rect(page)
    dpi = max(96, int(round(width / (rect.width / 72.0))))
    pix = page.get_pixmap(clip=rect, dpi=dpi, colorspace=pymupdf.csRGB)
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(out, quality=quality, method=6)
    doc.close()
    return im.size


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--figdir", required=True, type=Path)
    ap.add_argument("--out", default=Path("assets/images"), type=Path)
    ap.add_argument("--width", type=int, default=1500)
    ap.add_argument("--quality", type=int, default=92)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    for group, pattern in GROUPS.items():
        for k in SCENES:
            src = args.figdir / pattern.format(k=k)
            if not src.exists():
                print(f"MISSING {src}")
                continue
            out = args.out / f"wl_{group}_{k}.webp"
            size = render(src, out, args.width, args.quality)
            print(f"{out.name:22s} {size[0]}x{size[1]} {out.stat().st_size // 1024:5d} KB")


if __name__ == "__main__":
    main()
