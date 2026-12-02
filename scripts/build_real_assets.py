#!/usr/bin/env python3
"""Build the real-world comparison assets from the raw result PNGs.

The page used to slice these tiles out of the paper PDF (Teaser3), which produced
soft, resampled crops. This script instead reads the native per-method renderings
that the paper figures were made from, applies one identical crop window to every
method of a scene, and writes web-sized tiles. Identical windows keep each
twentytwenty slider pixel-aligned.

Usage (from the site root):
    python scripts/build_real_assets.py --repo <R01_AAAI-RealCASSI> [--out assets/images]

Source layout (relative to --repo):
    Final/CVPR_Results/Real_World_RGB/<Method>/<k>.png      k = 1..5
    Final/Real/CST-L/CST-L/cst_pred_scene<kk>.png           kk = 01..05
    Final/Real/PSRSCI/scene<k>.png
"""
import argparse
import json
from pathlib import Path

from PIL import Image

# method key -> (label, path template relative to --repo)
# CST-L is deliberately absent: Final/Real/CST-L/CST-L/cst_pred_scene0*.png is a
# different, spatially broken export than the CST column in the paper figure
# (scene 3 is upside down there), so it must not be published as CST.
METHODS = [
    ("tsanet", "TSA-Net", "Final/CVPR_Results/Real_World_RGB/TSANet/{k}.png"),
    ("dauhst", "DAUHST", "Final/CVPR_Results/Real_World_RGB/DAUHST/{k}.png"),
    ("padut", "PADUT", "Final/CVPR_Results/Real_World_RGB/PADUT/{k}.png"),
    ("rdluf", "RDLUF", "Final/CVPR_Results/Real_World_RGB/RDLUF/{k}.png"),
    ("dpu", "DPU", "Final/CVPR_Results/Real_World_RGB/DPU/{k}.png"),
    ("ssr", "SSR", "Final/CVPR_Results/Real_World_RGB/SSR/{k}.png"),
    ("lade", "LADE-DUN", "Final/CVPR_Results/Real_World_RGB/LADE-DUN/{k}.png"),
    ("psrsci", "PSRSCI", "Final/Real/PSRSCI/scene{k}.png"),
    ("ours", "Ours", "Final/CVPR_Results/Real_World_RGB/Ours/{k}.png"),
]

# The raw renderings are 660x660 with a dark optical margin. The paper crops into
# the sample, so use the same idea: one centred square, shared by every method.
SIDE = 600          # crop side in source pixels
OUT = 560           # saved tile edge
SCENES = range(1, 6)

# Camera sRGB of the same five scenes (the "Reference RGB" column of the paper figure).
REFS = "Final/Real/ref_RGB/{k}.png"


def crop_box(size, side=SIDE):
    """Centred square crop, snapped to the source grid."""
    w, h = size
    s = min(side, w, h)
    x = (w - s) // 2
    y = (h - s) // 2
    return (x, y, x + s, y + s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True, type=Path, help="R01_AAAI-RealCASSI root")
    ap.add_argument("--out", default=Path("assets/images"), type=Path)
    ap.add_argument("--side", type=int, default=SIDE)
    ap.add_argument("--size", type=int, default=OUT)
    ap.add_argument("--format", choices=["webp", "png"], default="webp")
    ap.add_argument("--quality", type=int, default=90)
    ap.add_argument("--ref-size", type=int, default=360)
    args = ap.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    manifest = []

    # Reference RGB: the camera sRGB of each scene, used as a colour reference next
    # to the reconstructions. Same 1:1 crop as the reconstructions would zoom in on
    # the sample, so keep the full frame the camera saw.
    for k in SCENES:
        src = args.repo / REFS.format(k=k)
        if not src.exists():
            print(f"MISSING: {src}")
            continue
        with Image.open(src) as im:
            tile = im.convert("RGB").resize((args.ref_size, args.ref_size), Image.LANCZOS)
        out = args.out / f"ref_s{k}.webp"
        tile.save(out, quality=args.quality, method=6)
        manifest.append({
            "file": out.name, "scene": k, "method": "Reference RGB",
            "source": str(src.relative_to(args.repo)).replace("\\", "/"),
            "w": tile.width, "h": tile.height, "bytes": out.stat().st_size,
        })
        print(f"{out.name:26s} {tile.width}x{tile.height} "
              f"{out.stat().st_size // 1024:5d} KB  <- {src.name}")

    for k in SCENES:
        for key, label, tmpl in METHODS:
            src = args.repo / tmpl.format(k=k)
            if not src.exists():
                print(f"MISSING: {src}")
                continue
            with Image.open(src) as im:
                im = im.convert("RGB")
                box = crop_box(im.size, args.side)
                tile = im.crop(box).resize((args.size, args.size), Image.LANCZOS)
            out = args.out / f"real_s{k}_{key}.{args.format}"
            if args.format == "webp":
                tile.save(out, quality=args.quality, method=6)
            else:
                tile.save(out, optimize=True)
            manifest.append({
                "file": out.name,
                "scene": k,
                "method": label,
                "source": str(src.relative_to(args.repo)).replace("\\", "/"),
                "crop": list(box),
                "w": tile.width,
                "h": tile.height,
                "bytes": out.stat().st_size,
            })
            print(f"{out.name:26s} {tile.width}x{tile.height} "
                  f"{out.stat().st_size // 1024:5d} KB  <- {src.name}")

    path = args.out / "real_assets.json"
    path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"manifest: {len(manifest)} tiles -> {path}")


if __name__ == "__main__":
    main()

