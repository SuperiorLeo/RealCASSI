#!/usr/bin/env bash
# Render scripts/eqs.tex (side-by-side conventional / ours) to assets/images/eq_pipelines.png
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p .cache
tectonic scripts/eqs.tex --outdir .cache
pdftoppm -png -r 400 .cache/eqs.pdf .cache/eq
python3 - <<'PY'
from PIL import Image
src, out = ".cache/eq-1.png", "assets/images/eq_pipelines.png"
im = Image.open(src).convert("RGB")
mask = im.convert("L").point(lambda v: 255 if v < 250 else 0)
bb = mask.getbbox()
im.crop(bb).save(out, optimize=True)
print(f"{out} {Image.open(out).size}")
PY