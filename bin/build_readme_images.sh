#!/bin/bash
# Photograph parts of docs/index.html for README.md (docs/img). Needs Google Chrome; set CHROME for another path.
#   bash bin/build_readme_images.sh
cd "$(dirname "$0")/.." || exit 1
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
T=$(mktemp -d); mkdir -p docs/img
shot() { # theme, part, width, height, scale, output
  sed "s/<html lang=\"en\">/<html lang=\"en\" data-theme=\"$1\">/" docs/index.html > docs/_shot.html
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --user-data-dir="$T/p" --force-device-scale-factor="$5" \
    --virtual-time-budget=6000 --window-size="$3,$4" --screenshot="$PWD/docs/img/$6" "file://$PWD/docs/_shot.html?fig=$2" >/dev/null 2>&1
}
shot light hero 1280 800 1.5 banner.png
shot light social 1280 640 1 social.png
for m in light dark; do
  shot $m spx 960 520 1.5 spx-$m.png
  shot $m issue 960 530 1.5 issue-$m.png
  shot $m swap 960 510 1.5 swap-$m.png
  shot $m repo 960 500 1.5 repo-$m.png
  shot $m sellndx 960 345 1.5 sellndx-$m.png
done
rm -f docs/_shot.html; rm -rf "$T"; ls -l docs/img
