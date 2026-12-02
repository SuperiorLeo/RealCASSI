#!/usr/bin/env bash
# Offline, asset and headless verification for the RealCASSI page.
# Requires python3 (Pillow) and node 22+ with a local Chrome; set CHROME if needed.
set -uo pipefail
cd "$(dirname "$0")/.."
status=0

echo "== offline scan (no remote URLs in index.html) =="
if grep -nE "https?://" index.html; then echo "FAIL: remote ref in index.html"; status=1; else echo "offline ok"; fi

echo "== vendored css/js remote scan =="
hits=$(grep -RnoE "https?://[^\"') ]+" assets/css assets/js \
  | grep -vE "creativecommons|jquery.org|w3.org|schema.org|opensource.org|github.com|fontawesome.com|paulirish.com|developer.mozilla.org" || true)
if [ -n "$hits" ]; then echo "$hits"; echo "FAIL: remote ref in vendored assets"; status=1; else echo "vendored assets offline ok"; fi

echo "== local references exist =="
missing=$(grep -oE '(src|href)="[^"]+"' index.html | sed -E 's/^[a-z]+="//; s/"$//' | grep -E '^assets/' \
  | while read -r f; do [ -e "$f" ] || echo "MISSING $f"; done)
if [ -n "$missing" ]; then echo "$missing"; status=1; else echo "all local refs exist"; fi

echo "== figure assets and slider pairs =="
python3 scripts/check_assets.py || status=1
python3 scripts/check_assets.py --sliders || status=1

echo "== headless Chrome checks (file:// desktop + mobile) =="
node scripts/check_page.mjs || status=1

exit $status
