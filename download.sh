#!/bin/bash
set -euo pipefail

mkdir -p data/raw/hinglish data/raw/wikipedia

echo "Downloading PHINC dataset..."
PHINC="data/raw/hinglish/PHINC.csv"

if [ ! -s "$PHINC" ]; then
    curl -L --fail --retry 3 \
      "https://huggingface.co/datasets/LingoIITGN/PHINC/resolve/main/PHINC.csv" \
      -o "$PHINC"
else
    echo "PHINC already exists; skipping."
fi

echo "Downloading Hindi Wikipedia dump..."
WIKI="data/raw/wikipedia/hiwiki-2026-12-01.xml.bz2"

if [ ! -s "$WIKI" ]; then
    curl -L --fail --retry 3 \
      "https://dumps.wikimedia.org/other/mediawiki_content_current/hiwiki/2026-12-01/xml/bzip2/hiwiki-2026-12-01-p1p1621311.xml.bz2" \
      -o "$WIKI"
else
    echo "Wikipedia dump already exists; skipping."
fi

echo "Verifying Wikipedia dump checksum..."
echo "c810c472d42aa7a44dbd668aaf8ca61cd3bf6d51a0b4f1b695293f758fd24e08  $WIKI" | shasum -a 256 -c -

echo "Downloads completed."
