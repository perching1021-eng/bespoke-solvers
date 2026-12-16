# o017-layout-projection-v11b1 (A-072 follow-up): projection v11b.1, PROJECTED, network ASSUMED

- **What:** v11b (`o017-layout-projection-v11b`) with ours' multigrid bytes corrected in `bench/model`. Asked for by orch's decision (a)
  at 09:36 UTC 16 Dec and Aniruddh's HUMAN DECISION relayed at 09:40 UTC ("do v11b.1 first, then stop"). **PROJECTED, network ASSUMED
  (O-002 open), node size 48 ASSUMED.**
- **Changed from v11b, nothing else:**
  1. the model's multigrid bytes (protected PR #218, branch `aniruddh/A-072-model-mg-bytes` at eea90088, merged as cc50df80; `model.patch`):
     - a z exchange sends whole planes, the level's 2G x ghost columns included (`poisson_mg.cpp` `ghosts()`: `D × L.sp`, with
       `L.sp = (nx + 2G) × Ny`, G = 1);
     - a level directly above an agglomeration makes one more exchange per cycle, charged 7/6 (`prolongFrom()` from an
       agglomerated level returns 0 fresh rings, so the first post-smoothing sweep keeps its exchange);
  2. the bytes constant refitted with that form on host6 job 021's counts: 24.641 → **23.074** B per face cell (`v11b1_counts.py`,
     `structure_constants.json`; messages unchanged at 5.8643 / 3.2857);
  3. v11b's ×1.136 sensitivity row is **dropped**, because its reason (the np 64 bytes residual) is fixed by 1 and 2.
- Everything else is v11b's: the calibration (lab-4 job 543, 7 of 9 blocks), Δt, D1 geometry, spans, pimpleFoam, the rows and
  Decision B (on primary, raw bytes and stock timing, v11b's three gated rows without the dropped one).
- **Script:** `v11b1proj.py` (sha256 f37403b63046…), generated from `v11bproj.py` with the edits in `v11b1proj-vs-v11bproj.diff`. It
  loads `mg_structure` from `V11B1_MODEL` (here the PR's `bench/model`) and asserts:
  - the primary row equals the desk check's corrected row (`a072-mg-bytes-residual-desk`) to 1e-9 at every point;
  - with `V11B_MODE=v111` it still reproduces v11.1's 16 rows × 7 points bit for bit (`v111repro.log`).
  - It ran on the laptop on 16 Dec at ~09:41 UTC: desk Python, no runs.

## Ours' busiest-rank multigrid bytes per cycle (host6 job 021)
| np | measured (max) | v11b model (24.641, z faces nx) | ratio | v11b.1 model (23.074) | ratio |
|---|---|---|---|---|---|
| 4 | 1 019 610 | 1 047 253 | 0.974 | 1 022 176 | **0.997** |
| 16 | 589 205 | 566 749 | 1.040 | 587 616 | **1.003** |
| 64 | 392 000 | 344 977 | 1.136 | 387 642 | **1.011** |

`bench/model` self-test 22 (#218) pins these within 2 %.

## Results (R = pimpleFoam / ours, cost per unit simulated time; `proj.md`)
| row | strong $10^3$ / $3\cdot10^3$ / $10^4$ / $3\cdot10^4$ / $10^5$ / $3\cdot10^5$ / $10^6$ | weak (all $p$) | Decision B strong; weak |
|---|---|---|---|
| **v11b.1 primary: node share, vs fair-timing pimpleFoam** | **9.70 / 8.90 / 6.19 / 5.66 / 4.22 / 4.43 / 4.84** | **8.63–8.69** | **PASS (1.15); PASS (1.00)** |
| v11b primary, as published | 9.66 / 8.85 / 6.17 / 5.69 / 4.33 / 4.58 / 5.06 | 8.59–8.64 | PASS (1.17); PASS (1.00) |
| change v11b.1 / v11b − 1 | +0.4 / +0.6 / +0.3 / −0.5 / −2.5 / −3.3 / −4.3 % | +0.4 to +0.5 % | |
| v11b.1 raw bytes, fair (sensitivity) | 9.52 / 8.67 / 5.72 / 5.04 / 2.76 / 3.08 / 3.14 | 8.19–8.63 | PASS (1.14); PASS (0.97) |
| v11b.1 node share, vs stock tutorial timing | 10.16 / 9.30 / 6.43 / 5.83 / 4.29 / 4.46 / 4.86 | 9.01–9.06 | PASS (1.13); PASS (1.00) |
| v11b.1 fair, pimpleFoam k0(p) log-linear | 9.77 / 9.15 / 7.16 / 8.21 / 9.79 / 14.45 / 20.06 | 8.86–9.67 | (not gated) |
| v11b.1 fair, pimpleFoam k0(p) power law | 9.81 / 9.37 / 8.42 / 12.77 / 23.69 / 47.60 / 87.76 | 8.99–14.26 | (not gated) |

- **Decision B passes on all three gated rows, strong and weak.**
- **Dominant term of ours:** strong is compute to $10^4$, bandwidth at $3\cdot10^4$–$10^5$, latency from $3\cdot10^5$; weak is compute
  throughout (as v11b).
- **The primary moves by at most −4.3 % (strong $10^6$).** Weak rises by about 0.5 %: the refitted constant is lower, and the weak
  blocks are wide.
- **The raw-bytes row moves more** (−10.7 / −14.0 / −15.6 % at strong $10^5$ / $3\cdot10^5$ / $10^6$). Raw charges the coarse levels'
  bytes in full, and those levels are the narrow blocks where the ghost columns add most. Node share (the primary) weights them by the
  share of a node's ranks still active.
- At $10^6$ the dropped ×1.136 row (4.94) sat above v11b.1's primary (4.84): it did not fully bracket the under-count.

## Disclosure
- **Not pre-registered.** v11b.1's numbers were computed desk-side (`a072-mg-bytes-residual-desk`, script-local wrapper) after v11b
  was verified by orch (09:19 UTC) and before the model change was proposed (09:30). The change rests on the count match from the
  code (0.974 / 1.040 / 1.136 → 0.997 / 1.003 / 1.011, and the inter-cycle exchange's bytes reproduced exactly), not on the outcome.
- v11b stays in the ledger as published, with v11b.1 beside it as the current projection.
- The model is PR #218's (eea90088) in `run.log`. #218 was then approved and merged by orch at 09:42 UTC as **cc50df80**. Rerun at
  09:43 UTC on main with `V11B1_MODEL=bench/model` (`run-main-cc50df80.log`): all 10 rows are identical, and the refit on main's model
  gives the same 5.8643 / 3.2857 / 23.074.

## Files
`v11b1proj.py`, `v11b1proj-vs-v11bproj.diff`, `run.log`, `proj.md`, `proj.json`, `v111repro.log`, `v11b1_counts.py`,
`v11b1_counts-vs-v11b_counts.diff`, `structure_constants.json`, `model.patch` (PR #218 vs main 2da7a425). The calibration, counts
and spans are v11b's (`o017-layout-projection-v11b`).
