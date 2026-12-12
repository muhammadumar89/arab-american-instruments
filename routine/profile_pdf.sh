#!/bin/sh
# Renders the company profile page to assets/arab-american-instruments-profile.pdf (move 5, ep23, 12 Dec 2026).
# Called by nightly_push.sh before the gate. Builds a scratch copy with AAI_BASE set to a file address (a copy built
# with AAI_BASE unset loads no CSS from file://, ep18), prints it with headless Chrome, and only replaces the PDF when
# the profile page's HTML changed since the last render (hash kept in assets/.profile.sha). Prints one line.
cd "$(dirname "$0")/.." || exit 1
C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PDF=assets/arab-american-instruments-profile.pdf; SHA=assets/.profile.sha
S=$(mktemp -d)
AAI_BASE="file://$S/site" AAI_OUT="$S/site" python3 -c "import os,build; build.OUT=os.environ['AAI_OUT']; build.main()" >/dev/null 2>&1 || { echo "PDF: scratch build failed"; rm -rf "$S"; exit 0; }
H=$( (sed -e "s#file://$S/site##g" "$S/site/profile/index.html"; cat assets/site.css) | shasum | cut -c1-12)
if [ -f "$PDF" ] && [ -f "$SHA" ] && [ "$(cat "$SHA")" = "$H" ]; then echo "PDF: unchanged ($H)"; rm -rf "$S"; exit 0; fi
"$C" --headless=new --disable-gpu --no-pdf-header-footer --user-data-dir="$S/chr" --virtual-time-budget=8000 --print-to-pdf="$S/out.pdf" "file://$S/site/profile/index.html" >/dev/null 2>&1
if [ -s "$S/out.pdf" ]; then cp "$S/out.pdf" "$PDF"; echo "$H" > "$SHA"; echo "PDF: rendered $(du -k "$PDF" | cut -f1) KB ($H)"; else echo "PDF: render failed, previous PDF kept"; fi
rm -rf "$S"
