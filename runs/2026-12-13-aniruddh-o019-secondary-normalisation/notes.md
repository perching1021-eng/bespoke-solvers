# O-019 secondary analysis: the five quantities in two normalisations — SECONDARY, POST-HOC, NOT CLAIMED

**Why.** Aniruddh's decision (via orch, 2026-12-13 06:24 UTC, "middle path"): B.1 keeps each code's own $u_\tau$ for every claim (spec and
ADR-0003 untouched). The report carries this secondary analysis, labelled as such, and a question to Prof. Konduri.

**Method.** `secondary.py` uses `compare.py`'s own functions with the normalisation as a parameter (`wall_units(..., ut_override)`); nothing
in `compare.py` or the spec changes. *own*: each code's own $u_\tau$ (the gate). *dns*: $y^+$ and the fluctuations scaled with the DNS
$u_\tau$, i.e. $\mathrm{Re}_\tau$ = 392.24 (MKM). σ from the halves in the same normalisation. In each normalisation the bar is recomputed
from pimpleFoam's 40x50x30 errors (ε + 0.01) and B.1 is ε + 2σ ≤ bar ($\mathrm{Re}_\tau$ not in this table; it is unchanged); B.3b(a)
is ε_ref − ε_base ≤ 2σ_comb for the refinement pairs that have records. Only registered records are used (list in `secondary.json`).
Full tables: `secondary.txt`.

**Results.**

| | own $u_\tau$ (the gate) | DNS $u_\tau$ (secondary) |
|---|---|---|
| bar $U^+$ / $u'^+$ / $v'^+$ / $w'^+$ / $uv^+$ | 0.115 / 0.189 / 0.196 / **0.145** / 0.082 | **0.044** / 0.116 / 0.288 / 0.248 / 0.262 |
| pimpleFoam 40x50x30 $w'^+$ | 0.1347 | 0.2383 |
| ours 40x50x30 $w'^+$ | 0.2022: B.1 **FAIL** | 0.2068: B.1 pass |
| ours 40x50x60, 60x76x90 (v1, v4), 90x114x135 | B.1 pass | B.1 pass |
| ours 40x50x60 → 60x76x90 (v1) | B.3b(a) **FAIL** $u'^+$ +0.0255 / 0.0208 | **FAIL** $u'^+$ +0.0250 / 0.0212 |
| ours 60x76x90 → 90x114x135 (v4 gates) | pass | **FAIL** $u'^+$ +0.0149 / 0.0143 |
| pimpleFoam 40x50x30 → 60x76x45 (A-011) | pass | pass |
| pimpleFoam 40x50x60 → 60x76x90 (A-011) | pass | pass |

**Reading (not claimed).**
- In the DNS normalisation ours passes B.1 on pimpleFoam's own mesh, and the U+ bar tightens from 0.115 to 0.044. Ours is 0.031–0.034 on
  every mesh there; pimpleFoam itself is at 0.034.
- The B.3b(a) $u'^+$ problem does not go away with the normalisation: 40x50x60 → 60x76x90 fails in both. The v4 gate pair
  60x76x90 → 90x114x135 would fail by 0.0006 in the DNS normalisation: with the DNS $u_\tau$, the finest mesh's lower $\mathrm{Re}_\tau$
  (387) no longer offsets its outer $u'^+$ deficit.
- So the normalisation alone would not settle the cell ratio: the 40x50x30 → 60x76x45 pair for ours has no record (the optional
  exploratory run in Aniruddh's decision).
