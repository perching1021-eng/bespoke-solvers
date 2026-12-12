#!/usr/bin/env bash
# Fetch MKM channel profiles into data/ with provenance.  Usage: ./fetch_mkm.sh [395|590|180]
# 395 URL given by Aniruddh. The 590/180 paths follow the same pattern; verified 2026-12-11 (HTTP 200, headers Re_tau 587.19, 178.12; O-001).
set -euo pipefail
RE="${1:-395}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASE="${MKM_BASE:-https://torroja.dmt.upm.es/turbdata/agard/chapter5/PCH10/chan${RE}/profiles}"
OUT="$HERE/data"; [ "$RE" = 395 ] || OUT="$HERE/data-$RE"
mkdir -p "$OUT"; cd "$OUT"
for f in "chan${RE}.means" "chan${RE}.reystress"; do curl -fsSL -o "$f" "$BASE/$f"; done
# compare.py expects chan395.* names in a data dir; keep the original names and add generic links
ln -sf "chan${RE}.means" chan395.means 2>/dev/null || true
ln -sf "chan${RE}.reystress" chan395.reystress 2>/dev/null || true
{ echo "source: $BASE"; echo "fetched_utc: $(date -u +%FT%TZ)"; sha256sum "chan${RE}.means" "chan${RE}.reystress"; } > PROVENANCE.txt
cat PROVENANCE.txt; echo "--- header of chan${RE}.means:"; head -n 30 "chan${RE}.means"
