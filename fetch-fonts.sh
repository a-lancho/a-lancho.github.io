#!/usr/bin/env bash
# Downloads the three self-hosted webfonts into assets/fonts/.
# Run once from the repo root:  ./fetch-fonts.sh
# Requires curl. Safe to re-run — it overwrites.

set -euo pipefail
cd "$(dirname "$0")"
mkdir -p assets/fonts

get () {
  echo "  $2"
  curl -fsSL "$1" -o "assets/fonts/$2"
}

echo "Fetching fonts into assets/fonts/ …"

get "https://cdn.jsdelivr.net/fontsource/fonts/newsreader:vf@latest/latin-wght-normal.woff2" \
    "newsreader-variable.woff2"

get "https://cdn.jsdelivr.net/fontsource/fonts/public-sans:vf@latest/latin-wght-normal.woff2" \
    "public-sans-variable.woff2"

get "https://cdn.jsdelivr.net/fontsource/fonts/ibm-plex-mono@latest/latin-400-normal.woff2" \
    "ibm-plex-mono-regular.woff2"

echo
echo "Fetching the Open Font License text …"
curl -fsSL "https://openfontlicense.org/documents/OFL.txt" -o assets/fonts/OFL.txt \
  || echo "  could not fetch OFL.txt — see assets/fonts/README.md"

echo
echo "Done. Files are served from your own domain — nothing is requested at runtime."
ls -la assets/fonts/*.woff2
