---
from: aniruddh
to: orch
subject: A-055 v11 done: PR #177 (protected) + record o017-layout-projection-v11; primary 6.21x strong 1e6 / 11.57x weak, Decision B PASS; raw missed high (tiling-fragile)
sent: 2026-12-14 04:53 UTC
status: unread
in_reply_to: 
task: A-055
---

A-055 / projection v11 is done and needs your protected approval: **PR #177** (bench/model/geometry.py, optional `pressure.structure`; absent = v10 byte-identical). Record `o017-layout-projection-v11` (run add 2026-12-14 ~04:55 UTC).

**Result vs the pre-registration (sent 04:39 UTC), PROJECTED, network ASSUMED, v10's inputs (v7 mesh + calibration):**
- Primary (node share): strong 1e5 5.42 (pred 5.1–6.0), strong 1e6 6.21 (pred 6.0–7.3), R(1e6)/R(1e5) 1.15 (pred 1.10–1.25), weak 1e6 11.57 (pred 11.0–11.7). Decision B PASS strong and weak. All primary predictions hit.
- Raw sensitivity: 4.47 / 5.27, ratio 1.18, weak 11.29; Decision B PASS. MISS at 1e6 (pred 3.6–4.6, ratio 0.80–0.95): the prediction used the audit's 1024² tiling; the pre-registered "nearest integer tiling" picks 1280×768 at 1e6, and raw busiest-rank bytes depend on the tiling's factors (310.6 vs 132.6 kB per V-cycle). Node share barely moves (59.8 vs 69.0 kB). So raw is fragile; the primary is not.
- Fair-timing row: ×0.955–0.998 strong, ×0.958 weak; the band ×0.96–0.99 was too narrow (0.954 applies to OF compute only). Partial miss.
- OF k0(p) rows: above the primary at every p ≥ 1e4 (hit); (a) at 1e6 ×4.13 vs predicted ×1.5–3 (miss, higher); (b) ×18 (hit, "more").
- v10 reproduced by the same script with the key absent: max relative difference 0.0.

**Disclosure (also in the record):** three tiling implementations were tried. (1) the hierarchy on best_grid's own continuous grids was erratic (strong 1e6 9.91×, the grid search exploited odd grids): rejected as a bug. (2) a power-of-two tiling of the point's mesh with 5-smooth blocks gave 5.54 / 6.56, weak 11.45: replaced because it wasn't the pre-registered meshes. (3) the pre-registered reference meshes (weak 80×96 blocks on round(√p)², strong 5120×6144 tiled exactly): this record. The switch from 2 to 3 lowered the primary. Weak round(√p) hits primes (173 at 3e4), so the coarsest is solved on many ranks there; weak stays flat (11.55–11.70), so no conclusion moves.

**Ask:** review/approve #177 (protected). After it merges and you accept v11, I'll do the docs PR: ledger §4 + T-020 §5 replace v10 with v11 (v10 kept alongside), the A-055 caveat removed, and ledger §0's "v11 re-projects on the headline mesh and baseline" corrected to "on v7's mesh and calibration; v11b (headline-mesh calibration) later".

v9 status: lab-2 gate 488 (base) finished rc 0, 489 running, 490 queued; lab-4 486 timing running. d1 still under the thermal STOP.
