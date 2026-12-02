#!/usr/bin/env python3
"""Rasterize the paper's PDF figures into web PNGs with tight content crops.

Usage:
    python3 scripts/build_assets.py --figdir <Fig dir> --out assets/images --stage figures

Stages:
    figures  - full figures (teaser, pipeline, results, benchmark, wavelength, toy)
    panels   - RealCASSI5 panel crops (added in Task 3)
    sliders  - grid-sliced before/after tiles (added in Task 3)
"""
import argparse
import json
from pathlib import Path

import fitz  # PyMuPDF
from PIL import Image, ImageDraw

FIGURES = {
    "Teaser3": "teaser",
    "pipeline3": "pipeline",
    "simu_aaai": "res_simu",
    "real_aaai": "res_real",
    "Sup_vis_bench_now2": "bench_now",
    "Sup_rgb_bench_com": "bench_gt",
    "Sup_vis_realcassi_ben2": "bench_cmp",
    "Sup_vis_eccv_smu_l_1": "wl_simu_1",
    "Sup_vis_eccv_smu_l_2": "wl_simu_2",
    "Sup_vis_eccv_smu_l_3": "wl_simu_3",
    "Sup_vis_eccv_smu_l_4": "wl_simu_4",
    "Sup_vis_eccv_toy_1": "toy_1",
    "Sup_vis_eccv_toy_2": "toy_2",
    "Sup_vis_eccv_toy_3": "toy_3",
    "Sup_vis_eccv_toy_4": "toy_4",
    "RealCASSI5": "net_full",
}

MANIFEST = []


def _nonwhite_ratio(im):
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


def content_rect_pt(page, pad=2.0):
    """Content bounding box (in PDF points) of a page, ignoring white margins."""
    dpi = 72
    pix = page.get_pixmap(dpi=dpi, colorspace=fitz.csRGB)
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    mask = im.convert("L").point(lambda v: 255 if v < 250 else 0)
    bb = mask.getbbox()
    if not bb:
        return page.rect
    scale = 72.0 / dpi
    x0, y0, x1, y1 = [v * scale for v in bb]
    rect = fitz.Rect(x0 - pad, y0 - pad, x1 + pad, y1 + pad)
    return rect & page.rect


def export_pdf(pdf_path, out_png, dpi=300, max_w=6000):
    doc = fitz.open(pdf_path)
    page = doc[0]
    rect = content_rect_pt(page)
    w_in = rect.width / 72.0
    eff_dpi = int(min(dpi, max_w / w_in)) if w_in > 0 else dpi
    eff_dpi = max(eff_dpi, 150)
    pix = page.get_pixmap(clip=rect, dpi=eff_dpi, colorspace=fitz.csRGB)
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_png, optimize=True)
    entry = {
        "file": out_png.name,
        "source": Path(pdf_path).name,
        "w": im.width,
        "h": im.height,
        "dpi": eff_dpi,
        "nonwhite_ratio": round(_nonwhite_ratio(im), 3),
    }
    MANIFEST.append(entry)
    doc.close()
    status = "PASS" if (im.width >= 800 and im.height >= 200 and entry["nonwhite_ratio"] >= 0.15) else "CHECK"
    print(f"{status}: {out_png.name} {im.width}x{im.height} dpi={eff_dpi} nonwhite={entry['nonwhite_ratio']:.2f}")
    return entry


def render_tight(pdf_path, dpi=300, max_w=6000):
    """Render a PDF page clipped to its non-white content bbox."""
    doc = fitz.open(pdf_path)
    page = doc[0]
    rect = content_rect_pt(page)
    w_in = rect.width / 72.0
    eff = int(min(dpi, max_w / w_in)) if w_in > 0 else dpi
    eff = max(eff, 150)
    pix = page.get_pixmap(clip=rect, dpi=eff, colorspace=fitz.csRGB)
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    doc.close()
    return im


def _downscale(im, maxdim=800):
    t = im.copy()
    t.thumbnail((maxdim, maxdim))
    return t


def _nonwhite(px, x, y):
    r, g, b = px[x, y][:3]
    return min(r, g, b) < 250


def _axis_profile(im, axis):
    """Per-row (axis='row') or per-column ('col') fraction of non-white pixels."""
    px = im.convert("RGB").load()
    w, h = im.size
    prof = []
    if axis == "row":
        for y in range(h):
            prof.append(sum(1 for x in range(w) if _nonwhite(px, x, y)) / w)
    else:
        for x in range(w):
            prof.append(sum(1 for y in range(h) if _nonwhite(px, x, y)) / h)
    return prof


def detect_bands(prof, thresh=0.5, min_len_frac=0.01):
    """Group contiguous indices whose profile >= thresh into (start, end) bands."""
    n = len(prof)
    min_len = max(1, int(n * min_len_frac))
    bands, start = [], None
    for i, v in enumerate(prof):
        if v >= thresh and start is None:
            start = i
        elif v < thresh and start is not None:
            if i - start >= min_len:
                bands.append((start, i))
            start = None
    if start is not None and n - start >= min_len:
        bands.append((start, n))
    return bands




def crop_frac(im, box):
    w, h = im.size
    x0, y0, x1, y1 = box
    return im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)))


def save_png(im, out_png):
    out_png.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_png, optimize=True)
    entry = {"file": out_png.name, "w": im.width, "h": im.height,
             "nonwhite_ratio": round(_nonwhite_ratio(im), 3)}
    MANIFEST.append(entry)
    print(f"PASS: {out_png.name} {im.width}x{im.height} nonwhite={entry['nonwhite_ratio']:.2f}")


# fractional boxes relative to the tight-cropped RealCASSI5 figure
PANELS = [
    ("net_overview", (0.00, 0.00, 0.99, 0.420)),
    ("net_projection", (0.07, 0.438, 0.40, 0.647)),
    ("net_prior", (0.41, 0.432, 0.995, 0.647)),
    ("net_pgsf", (0.00, 0.648, 0.995, 1.000)),
]


def stage_panels(figdir, outdir):
    im = render_tight(figdir / "RealCASSI5.pdf")
    for name, box in PANELS:
        save_png(crop_frac(im, box), outdir / f"{name}.png")


# source stem, debug name, expected row/col counts, and (row_idx, col_idx, out_name) picks
SLICERS = [
    # Teaser3: 5 scenes x 12 columns of sRGB (spectral panel cropped off at x=0.876).
    # Each scene is paired with a different baseline vs Ours (col 10).
    {"stem": "Teaser3", "dbg": "teaser", "rows": 5, "cols": 12,
     "row_y": (0.022, 0.976),
     "col_bounds": [0.0, 0.0804, 0.1550, 0.2296, 0.3044, 0.3787, 0.4535,
                    0.5279, 0.6029, 0.6773, 0.7521, 0.8262, 0.9004], "picks": [
        (0, 1, "teaser_s1_tsanet"), (0, 10, "teaser_s1_ours"),
        (1, 2, "teaser_s2_cst"), (1, 10, "teaser_s2_ours"),
        (2, 3, "teaser_s3_dauhst"), (2, 10, "teaser_s3_ours"),
        (3, 4, "teaser_s4_padut"), (3, 10, "teaser_s4_ours"),
        (4, 9, "teaser_s5_psrsci"), (4, 10, "teaser_s5_ours"),
    ]},
    # Benchmark: row 1 = conventional compression-only measurement, row 3 = ours, for all 10 scenes.
    {"stem": "Sup_vis_realcassi_ben2", "dbg": "bench", "rows": 4, "cols": 10, "picks": [
        (1, 0, "bench_s0_existing"), (3, 0, "bench_s0_ours"),
        (1, 1, "bench_s1_existing"), (3, 1, "bench_s1_ours"),
        (1, 2, "bench_s2_existing"), (3, 2, "bench_s2_ours"),
        (1, 3, "bench_s3_existing"), (3, 3, "bench_s3_ours"),
        (1, 4, "bench_s4_existing"), (3, 4, "bench_s4_ours"),
        (1, 5, "bench_s5_existing"), (3, 5, "bench_s5_ours"),
        (1, 6, "bench_s6_existing"), (3, 6, "bench_s6_ours"),
        (1, 7, "bench_s7_existing"), (3, 7, "bench_s7_ours"),
        (1, 8, "bench_s8_existing"), (3, 8, "bench_s8_ours"),
        (1, 9, "bench_s9_existing"), (3, 9, "bench_s9_ours"),
    ]},
]

PAIRS = [
    ("teaser_s1_tsanet", "teaser_s1_ours"),
    ("teaser_s2_cst", "teaser_s2_ours"),
    ("teaser_s3_dauhst", "teaser_s3_ours"),
    ("teaser_s4_padut", "teaser_s4_ours"),
    ("teaser_s5_psrsci", "teaser_s5_ours"),
] + [(f"bench_s{i}_existing", f"bench_s{i}_ours") for i in range(10)]


def _ensure_count(bands, n, axis_len):
    """Return exactly n bands; split the detected span evenly when rows are flush."""
    if not bands:
        return bands
    if len(bands) == n:
        return bands
    if len(bands) < n:
        lo, hi = bands[0][0], bands[-1][1]
        step = (hi - lo) / n
        return [(int(lo + i * step), int(lo + (i + 1) * step)) for i in range(n)]
    return bands


def stage_sliders(figdir, outdir):
    tiles = {}
    for cfg in SLICERS:
        stem, dbg = cfg["stem"], cfg["dbg"]
        im = render_tight(figdir / f"{stem}.pdf")
        if cfg.get("precrop"):
            x0, x1 = cfg["precrop"]
            im = im.crop((int(x0 * im.width), 0, int(x1 * im.width), im.height))
        small = _downscale(im, 1000)
        n, m = cfg["rows"], cfg["cols"]
        if cfg.get("col_bounds"):
            cb = cfg["col_bounds"]
            yb0, yb1 = cfg["row_y"]
            rfrac = [(yb0 + i * (yb1 - yb0) / n, yb0 + (i + 1) * (yb1 - yb0) / n) for i in range(n)]
            cfrac = [(cb[i], cb[i + 1]) for i in range(len(cb) - 1)]
            print(f"{stem}: manual grid {n}x{len(cfrac)}")
            dbgim = small.copy()
            dr = ImageDraw.Draw(dbgim)
            for a0, b0 in rfrac:
                dr.line([(0, a0 * small.height), (small.width, a0 * small.height)], fill=(255, 0, 0), width=2)
            for a0, b0 in cfrac:
                dr.line([(a0 * small.width, 0), (a0 * small.width, small.height)], fill=(0, 0, 255), width=2)
            dbgim.save(outdir / f"_debug_{dbg}.png")
        elif cfg.get("uniform"):
            # Regular grid: take the image-row block (thresh high enough to drop the
            # header/metric text rows) and divide it into equal rows; equal columns.
            rb = detect_bands(_axis_profile(small, "row"), thresh=0.7, min_len_frac=0.02)
            if len(rb) == n:
                rfrac = [(s / small.height, e / small.height) for s, e in rb]
                y0, y1 = rfrac[0][0], rfrac[-1][1]
            else:
                y0 = rb[0][0] / small.height if rb else 0.0
                y1 = rb[-1][1] / small.height if rb else 1.0
                rfrac = [(y0 + i * (y1 - y0) / n, y0 + (i + 1) * (y1 - y0) / n) for i in range(n)]
            sa = int(rfrac[len(rfrac) // 2][0] * small.height)
            sb = int(rfrac[len(rfrac) // 2][1] * small.height)
            strip = small.crop((0, sa, small.width, sb))
            cb = detect_bands(_axis_profile(strip, "col"), min_len_frac=0.02)
            cb = _ensure_count(cb, m, small.width)
            cfrac = [(s / small.width, e / small.width) for s, e in cb]
            print(f"{stem}: uniform rows {n}, detected cols {len(cb)}, y=[{y0:.3f},{y1:.3f}]")
            dbgim = small.copy()
            dr = ImageDraw.Draw(dbgim)
            for a0, b0 in rfrac:
                dr.line([(0, a0 * small.height), (small.width, a0 * small.height)], fill=(255, 0, 0), width=2)
            for a0, b0 in cfrac:
                dr.line([(a0 * small.width, y0 * small.height), (a0 * small.width, y1 * small.height)], fill=(0, 0, 255), width=2)
            dbgim.save(outdir / f"_debug_{dbg}.png")
        else:
            rbands = detect_bands(_axis_profile(small, "row"), min_len_frac=0.05)
            rbands = _ensure_count(rbands, cfg["rows"], small.height)
            if not rbands:
                print(f"FAIL: no row bands in {stem}")
                continue
            a, b = rbands[len(rbands) // 2]
            strip = small.crop((0, a, small.width, b))
            cbands = detect_bands(_axis_profile(strip, "col"), min_len_frac=0.02)
            cbands = _ensure_count(cbands, cfg["cols"], small.width)
            print(f"{stem}: rows={len(rbands)} cols={len(cbands)} (expected {cfg['rows']}x{cfg['cols']})")
            dbgim = small.copy()
            dr = ImageDraw.Draw(dbgim)
            for x0, x1 in rbands:
                dr.line([(0, x0), (small.width, x0)], fill=(255, 0, 0), width=2)
                dr.line([(0, x1), (small.width, x1)], fill=(255, 0, 0), width=2)
            for x0, x1 in cbands:
                dr.line([(x0, a), (x0, b)], fill=(0, 0, 255), width=2)
                dr.line([(x1, a), (x1, b)], fill=(0, 0, 255), width=2)
            dbgim.save(outdir / f"_debug_{dbg}.png")
            rfrac = [(s / small.height, e / small.height) for s, e in rbands]
            cfrac = [(s / small.width, e / small.width) for s, e in cbands]
        for r, c, name in cfg["picks"]:
            if r >= len(rfrac) or c >= len(cfrac):
                print(f"FAIL: pick ({r},{c}) out of range for {stem} (rows={len(rfrac)}, cols={len(cfrac)})")
                continue
            ry0, ry1 = rfrac[r]
            cx0, cx1 = cfrac[c]
            tiles[name] = crop_frac(im, (cx0, ry0, cx1, ry1))
    # normalize each pair to identical dimensions for twentytwenty
    for a, b in PAIRS:
        if a not in tiles or b not in tiles:
            print(f"FAIL: slider pair missing {a}/{b}")
            continue
        w = min(tiles[a].width, tiles[b].width)
        h = min(tiles[a].height, tiles[b].height)
        tiles[a] = tiles[a].resize((w, h), Image.LANCZOS)
        tiles[b] = tiles[b].resize((w, h), Image.LANCZOS)
    for name, im in tiles.items():
        save_png(im, outdir / f"{name}.png")


def stage_figures(figdir, outdir):
    for stem, out in FIGURES.items():
        src = figdir / f"{stem}.pdf"
        if not src.exists():
            print(f"MISSING SOURCE: {src}")
            continue
        export_pdf(src, outdir / f"{out}.png")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--figdir", required=True, type=Path)
    ap.add_argument("--out", default=Path("assets/images"), type=Path)
    ap.add_argument("--stage", default="figures", choices=["figures", "panels", "sliders", "all"])
    args = ap.parse_args()

    if args.stage in ("figures", "all"):
        stage_figures(args.figdir, args.out)
    if args.stage in ("panels", "all"):
        stage_panels(args.figdir, args.out)
    if args.stage in ("sliders", "all"):
        stage_sliders(args.figdir, args.out)

    manifest_path = args.out / "manifest.json"
    existing = []
    if manifest_path.exists():
        try:
            existing = json.loads(manifest_path.read_text())
        except Exception:
            existing = []
    by_file = {e["file"]: e for e in existing}
    for e in MANIFEST:
        by_file[e["file"]] = e
    manifest_path.write_text(json.dumps(sorted(by_file.values(), key=lambda e: e["file"]), indent=2))
    print(f"manifest: {len(MANIFEST)} entries written to {manifest_path}")


if __name__ == "__main__":
    main()