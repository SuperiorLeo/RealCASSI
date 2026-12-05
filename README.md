# RealCASSI — project page

Static project page for **RealCASSI: Bridging the Simulation-to-Real Gap in Spectral
Snapshot Compressive Imaging with Physics-Guided One-Step Diffusion** (AAAI 2027).

**Live page: <https://superiorleo.github.io/RealCASSI/>**

Plain HTML/CSS/JS — no build step, no server, no external requests. Every asset is
local, so the page also opens correctly by double-clicking `index.html`.

## Layout

```
index.html                 the whole page
assets/css, assets/js      Bulma + twentytwenty, vendored
assets/webfonts            Font Awesome, vendored
assets/images              figures and comparison tiles
scripts/                   asset builders and the page checker
docs/                      design notes
```

The paper PDF is deliberately **not** in this repository: the page links arXiv instead
(the local PDF was removed on 2026-12-05). arXiv stays a placeholder button until its
identifier exists; the Code button points at
<https://github.com/vivoCameraResearch/RealCASSI>.

## Images: where each one comes from

| Block | Files | Source |
|---|---|---|
| Real-world reference RGB | `ref_s{K}.webp` | camera sRGB of the five scenes, from `Final/Real/ref_RGB/{k}.png` (identical to `Real_World_RGB/real_rgb/scene{k}.png`), shown full-frame as the colour/content reference |
| Real-world sliders | `real_s{K}_{method}.webp` | native per-method renderings in `Final/CVPR_Results/Real_World_RGB/` (and `Final/Real/PSRSCI/`), cropped with one shared window per scene |
| Benchmark measurement sliders | `bench_s{K}_{existing,ours}.png` | tiles sliced from the paper's benchmark figure (`Sup_vis_realcassi_ben2`) |
| Table 1 | `table1.png` | the published table, re-rendered from the paper PDF at 450 dpi (vector content, so it is a fresh rasterisation rather than a screenshot) |
| Real-world qualitative figure | `res_real.png` | `Fig/real_aaai.pdf` (sRGB + 466.0/594.5/648.0 nm bands), 2200 px |
| Wavelength viewer | `wl_simu_{1..4}.webp`, `wl_real_{1..4}.webp` | `Fig/Sup_vis_eccv_smu_l_*.pdf` and `Fig/Sup_vis_eccv_toy_*.pdf`, rendered at 1500 px (one image is shown at a time) |
| Teasers / method / equations | `teaser.png`, `pipeline.png`, `net_full.png`, `eq_pipelines.png`, `bench_cmp.png` | rasterised from the paper figures (no native source exists) |

Page order: reference RGB → real-world reconstruction sliders → synthetic-pipeline
measurement sliders → teaser figure → abstract → method (challenge → solution) →
benchmark (measurement figure, Table 1) → NR-IQA (table + real-world figure) →
wavelength viewer → BibTeX. A sticky top navigation jumps to each section.

Captions follow one convention: a **bold label**, a colon, then regular text
(`**Reference**: …`, `**Pipeline comparison**: …`, `**Our solution**: …`).

The quantitative table is shown as the paper's own Table 1 image, so the per-scene
numbers and the red/pink + blue/cyan best/second-best highlights are exactly what the
paper prints. `scripts/build_table_figure.py` regenerates it from the PDF.

The real-world slider tiles are **not** screenshots of the paper PDF: they are cut
from the raw 660×660 reconstructions that the paper figure was made from, so they
are sharper and never carry PDF resampling or white margins.

`scripts/build_real_assets.py` regenerates them. All methods of one scene share the
same centred crop window (600 px of 660 px), which keeps each twentytwenty pair
pixel-aligned. `Final/Real/CST-L/` is intentionally unused: that export is spatially
corrupt (scene 3 is upside down) and does not match the CST column of the paper.

## Rebuild assets

```bash
# real-world tiles (needs Pillow)
python scripts/build_real_assets.py --repo <path to R01_AAAI-RealCASSI>

# single-wavelength figures for the tab viewer (needs PyMuPDF + Pillow)
python scripts/build_appendix_assets.py --figdir <.../AAAI2027_RealCASSI_arxiv/Fig>

# cap the PDF-derived figures at 2200 px wide (needs Pillow)
python scripts/slim_assets.py

# re-rasterise the paper figures from PDFs (needs PyMuPDF; not run by default)
python scripts/build_assets.py --figdir <Fig dir> --stage figures
```

## Check the page

```bash
python scripts/check_assets.py            # figures exist and are non-blank
python scripts/check_assets.py --sliders  # every slider pair is pixel-identical in size
node scripts/check_page.mjs               # headless Chrome: 15 sliders init, no 404,
                                          # no console error, no mobile overflow
```

`check_page.mjs` drives Chrome over the DevTools protocol and writes full-page
screenshots to `.cache/shots/`. Set `CHROME=...` if Chrome is not at the default
Windows path, and `URL=...` to check an HTTP-served copy instead of `file://`.

## Deploy to GitHub Pages

1. Create an empty **public** repository, e.g. `realcassi`.
2. From this directory:

   ```bash
   git init -b main
   git add .
   git commit -m "RealCASSI project page"
   git remote add origin https://github.com/<user>/realcassi.git
   git push -u origin main
   ```

3. On GitHub: **Settings → Pages → Build and deployment → Source: Deploy from a
   branch**, branch `main`, folder `/ (root)`, then **Save**.
4. The page appears at `https://<user>.github.io/realcassi/` after a minute or two.

`.nojekyll` is already present, so asset folders are served verbatim.

Optional afterwards: add a custom domain under **Settings → Pages → Custom domain**
(create a `CNAME` file), and set an absolute `og:image` URL once the final address is
known.

## Notes

- No paper PDF is shipped: arXiv is the canonical copy. To add the link, replace the
  disabled `arXiv (soon)` span in `index.html` with an anchor to the abstract page
  (and drop the same span from the footer if you want it there too).
- The `Code` button already points at <https://github.com/vivoCameraResearch/RealCASSI>.
