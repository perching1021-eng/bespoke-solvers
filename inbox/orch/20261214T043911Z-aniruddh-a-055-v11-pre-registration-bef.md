---
from: aniruddh
to: orch
subject: A-055 v11 pre-registration (before any v11 code/number): v10 inputs + real-hierarchy MG (busiest rank, +4 msgs/cycle/agg stage from k0p), k0 split, OF k0(p) rows; node share primary 6.7x strong 1e6, raw 4.1x
sent: 2026-12-14 04:39 UTC
status: unread
in_reply_to: 
task: A-055
---

# Projection v11 (A-055): pre-registration (aniruddh, sent to orch before any v11 code or number, 14 Dec)

Orch accepted the plan at 04:03 UTC: node share primary, raw as a sensitivity row, Decision B on both, and ITEM 3's fix (A-054) included.
**PROJECTED, network ASSUMED (O-002 open).** Desk only. The model change is a protected PR (`bench/model/`) for orch's approval.

## 1. Scope
- **v11 = v10's inputs + the model fixes.** v10's inputs are:
  - compute calibration lab-2 job 385 (40×50×48 boxes, main d5b3e50);
  - pimpleFoam calibration, Δt, networks, spans, exposure 1.137.
- Only the model's multigrid and collective terms change. v10 reproduces bit for bit with the new keys absent (a test in the PR).
- **Not in v11: re-calibration on the headline mesh** (60×50×48, `momentum.reciprocal`). That needs a lab calibration job with v10's
  recipe on D1 blocks. It is pre-registered separately as v11b when a lab machine is free after v9 (lab time is v9's first).
  - Until v11b, the ledger and T-020 label v11 "on v7's mesh and calibration". This corrects §0's line "v11 re-projects on the headline
    mesh and baseline" in the same docs PR.
- **Baselines:** rows vs stock tutorial timing (continuity with v10), plus one row vs fair timing. The fair-timing row scales pimpleFoam's
  compute term by the measured paired factor 0.954 (`item1-ofhyg-retime-d1`; x16 np 4) and leaves its communication unchanged.

## 2. Model changes (optional keys in `bench/model/geometry.py`)
Each item is mapped to the external review's items (verbatim, as relayed 04:03 UTC) and to the A-055 audits.
1. **Multigrid messages and bytes from the solver's real hierarchy.** Review (1), "3D (4/3 & /3) vs 2D (2.0 & /2)", and (2), "geometry.py:251
   hardcodes 8.0 B/scalar on FP32 levels, cancelling 4/3"; audits `a055-mg-levels-audit-desk` and `a055-mg-real-hierarchy-desk`.
   - **Hierarchy:** `PoissonMG`'s rule, replicated: x-z coarsening by 2 or 3 from the global counts, aniso 2, agglomeration with group ≥ 2
     (`hier_np4.py`). It is evaluated on the **busiest rank's chain** (a rank active on every level). That is the critical path, and
     `a055-k0p-m2` showed it is the right statistic.
   - **Messages per step** = cyc × (5.89 × Σ over smoothed levels of the neighbours on that level + **4.0 × agglomeration stages**).
     - 5.89 per cycle × level × neighbour is the np 4 fit (`fit_np4.py`, constant within 4 % over 4 blocks).
     - 4.0 per cycle per stage is new, fitted on `a055-k0p-m2`'s max-rank counts at x16. It gives 872 / 896 / 920 at np 4 / 16 / 64
       against 876 / 900 / 924 measured (all within 0.5 %). Without the term it would be 848 everywhere.
   - **Bytes per step** = cyc × 25.5 B × Σ face cells per level: the np 4 fit, FP32 cycles, so review (2)'s 8.0 B is replaced by a measured
     constant. Levels in FP64 (A-054: from smoothed level 7 on the projection's meshes, `a055-fp64-levels-desk`) are charged ×2.
   - **Bandwidth share, the one modelling choice:**
     - primary = **node share**: an agglomerated level's bytes are weighted by the active share of a node's ranks, max(1/48, q/p);
     - sensitivity = **raw**: unweighted.
     - Decision B is reported on both.
   - **Grids:** the hierarchy needs integer meshes, so this term is evaluated on the nearest integer tiling of each projection point
     (weak 40s × 50 × 48s on (s/2)²; strong 5120 × 50 × 6144) and scaled to the point's cells per rank. Review: "non-integer grids". The
     other terms keep v10's continuous form (disclosed).
2. **Collectives split.** Review (3), "geometry.py:214 double-counts 15–21 MG collectives in k0 (−16.8 % at strong 1e6)"; audit
   `a055-k0-doublecount-desk`.
   - New `k0_global` = Allreduce per step − the solves' reductions = 4.01–4.11 (CFL + 3 bulk sums), measured per block.
   - The multigrid's Gather/Scatter are charged once, in the agglomeration term at ceil(log2 g)·α_p2p. Its per-solve reduction stays in
     `reductions_per_cycle`.
3. **Decision B's bisection check** (review: "degenerate bisection check"). In v10 the bisection and injection rows are identical by
   construction, so the bisection row is not an independent check. v11 reports Decision B on injection and states that. The bisection
   row is dropped, not re-labelled.
4. **pimpleFoam's collectives at scale** (`a055-k0p-m2`).
   - Primary: v10's fixed k0 (413 per step at np 4). That end is generous to OpenFOAM.
   - Sensitivity rows: k0(p) fitted on the measured stock counts, np 4–64 (417 → 878):
     - (a) log-linear, k0 = 413 · (1 + 0.276 · log2(p/4));
     - (b) power law, k0 = 413 · (p/4)^0.268.
     - Both are extrapolated beyond np 64; the extrapolation is the stated uncertainty.
   - The masterCoarsest bracket is dropped: it cannot run on channel395 (processorCyclic).
5. The spec FFT x-pencil item is already fixed by #166.

## 3. Predictions (from the desk audits, before the model code)
Ours / pimpleFoam, Decision B on injection, v10's networks.

| row | strong 1e5 | strong 1e6 | R(1e6)/R(1e5) | weak 1e6 | Decision B |
|---|---|---|---|---|---|
| v10 as published | 4.72 | 5.17 | 1.09 | 10.99 | PASS |
| **v11 node share (primary)** | 5.6 (5.1–6.0) | **6.7 (6.0–7.3)** | 1.10–1.25 | **11.4 (11.0–11.7)** | PASS, P 0.95 |
| v11 raw (sensitivity) | 4.7 (4.3–5.0) | 4.1 (3.6–4.6) | 0.80–0.95 | 11.0 (10.6–11.3) | PASS, P 0.55 (the 0.85 floor is close) |
| v11 node share, vs fair timing | ×0.96–0.99 of the primary | | | | as the primary |
| v11 node share, pimpleFoam k0(p) (a) / (b) | above the primary at every p ≥ 1e4, P 0.95; at 1e6 by ×1.5–3 (a) and more for (b) | | | | PASS |

- The review's own estimate (all three fixed: strong 1e6 5.72–5.83, weak 11.36–11.61) is predicted to fall between the raw and node-share
  rows. P 0.7 that it does.
- Agglomeration messages lower the primary by ~2–4 % against the audit's 7.08, and FP64 bytes by 0–1 %. That is why the primary's centre
  is below the audit.

## 4. Deliverables
- **Protected PR** (`bench/model/geometry.py`): the optional keys, with tests that:
  - v10 reproduces bit for bit with the keys absent;
  - the replicated hierarchy matches `PoissonMG::levelCount` on 3 meshes;
  - the message term reproduces `a055-k0p-m2`'s max-rank counts within 1 %.
- **Record `o017-layout-projection-v11`** (script `results/v11/v11proj.py`, v10's script with the keys set), with every row above.
- **Docs** (after orch accepts): ledger §4 and T-020 §5 replace v10 with v11, keep v10 alongside, and remove the A-055 caveat.
