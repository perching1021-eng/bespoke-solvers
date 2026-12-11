# Reference data: Moser, Kim & Mansour (1999), $\mathrm{Re}_\tau = 395$

- **Paper:** R. D. Moser, J. Kim, N. N. Mansour, "Direct numerical simulation of turbulent channel flow up to $\mathrm{Re}_\tau = 590$", *Phys. Fluids* 11, 943 (1999).
- **Files:** `chan395.means` (mean velocity and pressure), `chan395.reystress` (Reynolds stresses), from the AGARD database at
  `https://torroja.dmt.upm.es/turbdata/agard/chapter5/PCH10/chan395/profiles/` (URL given by Aniruddh).
- **In the repo:** `data/chan395.means`, `data/chan395.reystress` and `data/SHA256SUMS`, fetched 2026-12-11 by the previous attempt from
  the URL above and salvaged here (checksums verified). Header: $\mathrm{Re}_\tau = 392.24$, 257 points, normalisation $u_\tau$, $h$.
  `./fetch_mkm.sh` re-downloads them (and writes `PROVENANCE.txt`). The UT Austin host refused connections from the laptop.
- **Hold-outs (ADR-0007, O-001):** `./fetch_mkm.sh 590` → `data-590/`, `./fetch_mkm.sh 180` → `data-180/` (URL pattern unverified).
  Compare with `compare.py --ref ../reference/data-590 --re-target 590 ...`.

## Column mapping (verified 2026-12-11 against the headers; `compare.py --self-test-real` passes and reads the names directly)
| File | Columns |
|---|---|
| `chan395.means` | `y` ($y/\delta$), `y+`, `Umean` ($U^+$), `dUmean/dy`, `Wmean`, `dWmean/dy`, `Pmean` |
| `chan395.reystress` | `y`, `y+`, `R_uu`, `R_vv`, `R_ww`, `R_uv`, `R_uw`, `R_vw` (wall units, $u_\tau^2$) |

`compare.py` reads column names from the last comment line before the data. It falls back to the
positions above, and prints which mapping it used.
