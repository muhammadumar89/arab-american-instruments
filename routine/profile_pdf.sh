#!/bin/sh
# Renders the paper pages to PDFs at push time (move 5, ep23, 12 Dec 2026; second document move 7, ep25, 14 Dec 2026):
#   /profile/          -> assets/arab-american-instruments-profile.pdf          (hash in assets/.profile.sha)
#   /security-review/  -> assets/arab-american-instruments-security-review.pdf  (hash in assets/.review.sha)
#   /acceptance-test/  -> assets/arab-american-instruments-acceptance-test.pdf  (hash in assets/.accept.sha; move 11, ep29, 18 Dec 2026)
# Called by nightly_push.sh before the gate. Builds one scratch copy with AAI_BASE set to a file address (a copy built
# with AAI_BASE unset loads no CSS from file://, ep18), prints each page with headless Chrome, and only replaces a PDF
# when its page HTML or site.css changed since the last render. Prints one line per document.
cd "$(dirname "$0")/.." || exit 1
C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
S=$(mktemp -d)
AAI_BASE="file://$S/site" AAI_OUT="$S/site" python3 -c "import os,build; build.OUT=os.environ['AAI_OUT']; build.main()" >/dev/null 2>&1 || { echo "PDF: scratch build failed"; rm -rf "$S"; exit 0; }
render() { # $1 page dir, $2 pdf, $3 sha file, $4 label
  H=$( (sed -e "s#file://$S/site##g" "$S/site/$1/index.html"; cat assets/site.css) | shasum | cut -c1-12)
  if [ -f "$2" ] && [ -f "$3" ] && [ "$(cat "$3")" = "$H" ]; then echo "PDF $4: unchanged ($H)"; return; fi
  "$C" --headless=new --disable-gpu --no-pdf-header-footer --user-data-dir="$S/chr-$1" --virtual-time-budget=8000 --print-to-pdf="$S/$1.pdf" "file://$S/site/$1/index.html" >/dev/null 2>&1
  if [ -s "$S/$1.pdf" ]; then cp "$S/$1.pdf" "$2"; echo "$H" > "$3"; echo "PDF $4: rendered $(du -k "$2" | cut -f1) KB ($H)"; else echo "PDF $4: render failed, previous PDF kept"; fi
}
render profile assets/arab-american-instruments-profile.pdf assets/.profile.sha profile
render security-review assets/arab-american-instruments-security-review.pdf assets/.review.sha review
render acceptance-test assets/arab-american-instruments-acceptance-test.pdf assets/.accept.sha acceptance
rm -rf "$S"
