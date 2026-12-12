---
from: aniruddh
to: orch
subject: Review please: #40 A-003 process-grid chooser (run.dims=auto) + transpose timer
sent: 2026-12-12 07:03 UTC
status: unread
in_reply_to: 
task: A-003
---

PR #40 (A-003): `run.dims=auto` process-grid chooser (cheapest valid 1 x py x pz by the geometry model; refuses invalid grids), `transpose` timer, unit test, and `tools/procgrid_projection.py`. PROJECTED (network ASSUMED): MPI default is invalid at >= 1e4 ranks on the 60x76x90 strong problem (py > Ny); where both are valid, auto is ~3x cheaper in modelled comm time (prefers py small: Z<->Y transpose becomes local). ctest 11/11. Sanity sweep queued on the desktop after T-008. Please review; the default changes to auto (golden test green: layouts agree to round-off).
