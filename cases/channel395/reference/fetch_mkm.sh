#!/usr/bin/env bash
# Fetch MKM Re_tau=395 profiles into data/ with provenance (T-003).
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASE="https://torroja.dmt.upm.es/turbdata/agard/chapter5/PCH10/chan395/profiles"
mkdir -p "$HERE/data"; cd "$HERE/data"
for f in chan395.means chan395.reystress; do curl -fsSL -o "$f" "$BASE/$f"; done
{ echo "source: $BASE"; echo "fetched_utc: $(date -u +%FT%TZ)"; sha256sum chan395.means chan395.reystress; } > PROVENANCE.txt
cat PROVENANCE.txt; echo "--- header of chan395.means:"; head -n 30 chan395.means
