#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
PYTHON="${PYTHON:-python3}"
test -f data/ahr.pbf && test -f data/dlr.zip || "$PYTHON" fetch.py
sha256sum -c INPUT_SHA256.txt
mkdir -p output
"$PYTHON" audit.py > output/receipt.json.tmp
mv output/receipt.json.tmp output/receipt.json
"$PYTHON" draw.py
