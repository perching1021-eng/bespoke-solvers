# o017-layout-projection-v11 (A-055): projection v11, PROJECTED, network ASSUMED

- **What:** O-017's layout projection re-run with the external review's three multigrid-model fixes (A-055) and pimpleFoam k0(p)
  sensitivity rows. Pre-registered before any v11 code or number: `prereg-v11.md` (sent to orch 2026-12-14 04:39 UTC).
- **Inputs = v10's** (`o017-layout-projection-v10`): ours' compute calibration lab-2 job 385 (40×50×48 boxes, main d5b3e50), pimpleFoam
  calibration, Δt, networks, spans, exposure 1.137. So v11 is **on v7's mesh and calibration**, not on the headline mesh (60×50×48 +
  `momentum.reciprocal`). That needs a lab calibration (v11b, pre-registered separately when a lab is free after v9).
- **Model:** `bench/model/geometry.py` at 69a01e4b (branch `aniruddh/A-055-model-v11`, protected PR), new optional key
  `pressure.structure` (`model.patch`). With the key absent the model is unchanged: this script reproduces v10's published `proj.json`
  with a max relative difference of 0.0 (asserted in the script).
- **Script:** `v11proj.py` (sha256 3984aec6a70e…), run from the repo root on the laptop (desk Python, no solver runs), 2026-12-14
  ~04:50 UTC. Output `proj.md`, `proj.json`, `run.log`.

## Results (ours vs pimpleFoam cost per unit simulated time; vs stock tutorial timing unless the row says)

| row | strong 1e5 | strong 1e6 | R(1e6)/R(1e5) | weak 1e5 | weak 1e6 | Decision B |
|---|---|---|---|---|---|---|
| v10 as published (reproduced, 0.0 diff) | 4.72 | 5.17 | 1.09 | 11.00 | 10.99 | PASS |
| **v11 node share (primary)** | **5.42** | **6.21** | **1.15** | **11.67** | **11.57** | **PASS** (strong and weak) |
| v11 raw bytes (sensitivity) | 4.47 | 5.27 | 1.18 | 11.50 | 11.29 | PASS (strong and weak) |
| v11 node share vs fair-timing pimpleFoam | 5.34 | 6.20 | 1.16 | 11.18 | 11.09 | not separately required |
| v11 node share, pimpleFoam k0(p) log-linear | 12.46 | 25.68 | | 12.59 | 12.89 | |
| v11 node share, pimpleFoam k0(p) power law | 30.03 | 112.31 | | 14.91 | 18.78 | |
| v11 node share, k0 as v10 (fix 2 off) | 5.03 | 5.30 | | 11.59 | 11.48 | |
| v11 node share, no FP64 levels (A-054 off) | 5.43 | 6.22 | | 11.67 | 11.57 | |

Full rows at 1e3–1e6 and the primary's per-point multigrid structure (reference tiling, levels, agglomerations, messages, bytes) are in
`proj.md`. Decision B is on the injection network only (fix 3: v10's bisection row equalled injection by construction).

## Against the pre-registration

| prediction | measured | verdict |
|---|---|---|
| primary strong 1e5: 5.6 (5.1–6.0) | 5.42 | hit |
| primary strong 1e6: 6.7 (6.0–7.3) | 6.21 | hit (low half) |
| primary R(1e6)/R(1e5): 1.10–1.25 | 1.15 | hit |
| primary weak 1e6: 11.4 (11.0–11.7) | 11.57 | hit |
| primary Decision B PASS (P 0.95) | PASS | hit |
| raw strong 1e5: 4.7 (4.3–5.0) | 4.47 | hit |
| raw strong 1e6: 4.1 (3.6–4.6) | 5.27 | **miss (high)** |
| raw R(1e6)/R(1e5): 0.80–0.95 | 1.18 | **miss (high)** |
| raw weak 1e6: 11.0 (10.6–11.3) | 11.29 | hit (edge) |
| raw Decision B PASS (P 0.55) | PASS | hit |
| fair-timing row ×0.96–0.99 of the primary | strong ×0.955–0.998, weak ×0.958 | **partial miss**: the band was too narrow at both ends |
| k0(p) rows above the primary at every p ≥ 1e4 (P 0.95) | (a) ×1.15–4.13, (b) ×1.35–18.1 | hit |
| at 1e6 by ×1.5–3 for (a), more for (b) | (a) ×4.13, (b) ×18.1 | **miss for (a)** (higher); (b) hit |
| the review's estimate (strong 1e6 5.72–5.83, weak 11.36–11.61) lies between raw and node share (P 0.7) | strong: 5.27 < 5.72–5.83 < 6.21; weak: 11.29 < 11.36–11.61, top end 11.61 > 11.57 | hit for strong; weak's top end just outside |

Why the misses:
- **Raw at 1e6.** The prediction came from the A-055 desk audit's 1024 × 1024 tiling of 5120 × 6144 (5 × 6 blocks). The pre-registered rule
  ("the nearest integer tiling of each projection point") picks 1280 × 768 at p = 1e6 (4 × 8 blocks; 983,040 ranks is nearer 1e6 than
  1,048,576). Raw bytes on the busiest rank are dominated by the last agglomerated levels, which depend on the tiling's factors: 310.6 kB
  per V-cycle on 1024² (agglomeration down to one rank) against 132.6 kB on 1280 × 768 (the coarsest stays on a few ranks). Node share
  weights those levels by their active share, so it barely moves (59.8 against 69.0 kB). The raw row is therefore fragile, and the
  primary is not.
- **Fair timing.** The fair factor 0.954 applies to pimpleFoam's compute only. Where pimpleFoam is compute-bound (all weak points, strong
  1e3) the ratio goes to 0.954–0.958, and where its communication dominates (strong ≥ 3e5) it goes to 1. The band should have been
  [0.954, 1.0].
- **k0(p) (a) at 1e6.** The extrapolated log-linear k0 makes pimpleFoam's latency term dominate at 1e6 more strongly than the desk estimate
  assumed. Both k0(p) rows remain extrapolations beyond np 64 (the stated uncertainty).

## Disclosures
1. **Three implementations of the tiling; the third is the one pre-registered.** Garden-of-forking-paths risk, so all three are listed.
   The choice between them was by fidelity to the pre-registration's text, and the change from 2 to 3 lowered the primary.
   - (1) Hierarchy on the searched grid itself (best_grid's continuous grids, rounded): erratic (strong 1e6 9.91×). The grid search
     exploited hierarchy quirks of odd grids (e.g. 754 × 1326, a coarsest gathered over ~1e5 ranks). Rejected as a bug, not reported as a row.
   - (2) p rounded to a power of two, split to the box's shape on the point's own mesh, blocks rounded to 5-smooth sizes: primary
     strong 1e5/1e6 5.54/6.56, weak 1e6 11.45; raw 4.02/3.74, weak 10.84. Replaced because it was not the pre-registered meshes.
   - (3) The pre-registered reference meshes (`reference_tiling`): weak 80 × 96 blocks on round(√p)² ranks (40s × 50 × 48s on (s/2)²),
     strong 5120 × 50 × 6144 tiled exactly with px·pz nearest p and then the block nearest the box's shape. This record.
2. **Number theory of the weak tiling.** round(√p) is 173 (prime) at 3e4, 316 = 4·79 at 1e5 and 548 = 4·137 at 3e5. There the hierarchy
   cannot agglomerate further, and the coarsest grid is solved on many ranks (all-gather of 13–15 rounds charged). A real run would pick a
   smoother grid. The weak rows stay flat (primary 11.55–11.70 at every p) because weak is compute-dominated, so this does not move a
   conclusion. The compute of a large coarsest direct solve is not modelled.
3. **Continuous terms elsewhere.** Only the multigrid term uses the integer reference tiling. The other terms keep v10's continuous grids
   (pre-registered). Bytes are scaled from the reference blocks to the searched grid's blocks.
4. **Shadow spec.** `spec-shadow.json` (canonical sha 96802b25cb8e) is the spec v10 ran with (results/wt-model 20bd4ce) plus a
   `_note_v11`. Main's spec (559e65a1eaf3, #166) describes ours as built on the headline box, and v10's inputs need v10's spec. The script
   replaces ours' geometry block in either case.
5. **Calibration and mesh.** v7's mesh (40×50×48) and calibration, as v10. Not the headline 60×50×48 + `momentum.reciprocal` (v11b).
6. **Fitted constants.** 5.89 messages per cycle × level × neighbour and 25.5 B per face cell come from np 4 fits; 4.0 messages per
   agglomeration stage from `a055-k0p-m2` (np 4/16/64). All are extrapolated to 1e6 ranks.
7. **Network ASSUMED** (O-002 open): all rows are PROJECTED, not measured, and not a speedup claim (ADR-0007: speedups only from a
   CLAIMABLE scorecard).

## Reproduce
From the repo root, with `results/v11/bench/model` → a checkout of 69a01e4b's `bench/model` and `results/v11/bench/eval/spec.json` =
`spec-shadow.json`: `python3 results/v11/v11proj.py`. Model self-test: `python3 bench/model/geometry.py --self-test` (tests 15–18 cover
the hierarchy against the solver's describe(), the message counts against `a055-k0p-m2`, the share/FP64/k0 behaviour and the tiling).
