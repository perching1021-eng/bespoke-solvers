# Projection v11b (A-072): pre-registration (aniruddh, sent to orch at 07:22 UTC 16 Dec, before any v11b run, code or number)

Basis: Aniruddh's HUMAN DECISIONs relayed by orch at 07:06, 07:10 and 07:16 UTC. **PROJECTED, network ASSUMED (O-002 open), node
size 48 ASSUMED.**

## 1. What changes from v11.1 (`o017-layout-projection-v11-1`), and nothing else
1. **Ours' compute calibration** is re-measured on D1 blocks. Box spacing 60×50×48; the same block list as job 385: b8, b12, b16, b32,
   b36, b48, b64, b96, plus the x16 headline at np 4, `d1x16` = 240×50×192. The code is main **f2e2835a** with the v9 keys (mg mixed,
   guess zero, tol 0, 2 cycles, `time.cfl` 1.0, `momentum.reciprocal`, plus `projection.reciprocal`, `momentum.tendency_fp32` and
   `momentum.fused_stage` set true: the same code path as #213's defaults, proven bitwise in host6 job 018).
2. **Ours' Δt = 0.229784532** (`a063-regate-v9keys`, the scorecard manifest's), replacing 0.283915126. pimpleFoam's Δt stays 0.2.
3. **D1 geometry:**
   - weak reference tilings 60s × 50 × 48s, with A-064's legal-q rule;
   - the strong reference mesh is v11's in boxes, 7680 × 50 × 6144 (the same 128 × 128 boxes);
   - the multigrid spans recomputed for D1 with a037's span script.
4. **Multigrid structure constants** (5.89 messages per cycle × level × neighbour, 4.0 per agglomeration stage, 25.5 B per face cell):
   kept if the host6 counts (§2b) match the model's per-step messages and bytes within 5 % at every np; otherwise refitted on those
   counts (same functional form), with both reported. `k0_global` is re-measured from the D1 counts.
5. **D3:** the `pressure.structure` inputs move into the spec, in a protected `bench/model` PR for your approval. That PR holds no other
   model change; the D1 tilings and spans are inputs.
6. **Baselines:** the **primary row is vs fair-timing pimpleFoam**, the headline baseline since 14 Dec. v11's fair row scaled
   pimpleFoam's compute by the paired 0.954 (`item1-ofhyg-retime-d1`), and so does this one. Kept as other rows:
   - vs stock tutorial timing (continuity with v11.1);
   - raw bytes;
   - pimpleFoam k0(p) log-linear and power law.

   pimpleFoam's calibration, exposure 1.137 and the networks are unchanged (its mesh and settings are the same).

## 2. Runs (after your OK)
**(a) lab-4, slot X: ours' compute timing, v9a2 method, starting right away.** If lab-4 is busy, the job waits in its queue.
- Job 385's recipe: np 4 on 2×1×2, 1 thread, pinned P-cores, `--mpicount` on, no injection, long − short via `geometry.calibrate`.
- With the v9a2 method: `setarch -R` (ASLR off), a 60 s pre-burn before every long run, and 5 rounds with the block order reversed in
  even rounds; the fit uses the median round.
- Each long run lasts ≥ 10 s: step counts are set from job 385's per-step times, scaled by D1's cells. Short runs are as in job 385.
- **Spread rule:** (max − min) / median ≤ 5 % per block over the 5 rounds. A block above 5 % is re-timed once (5 new rounds; the
  re-time stands). If it is still above 5 %, it is excluded from the fit and disclosed. With fewer than 7 of 9 blocks left, v11b is not
  calibrated, and I report that instead of a projection.
- About 1 h.

**(b) host6, slot P (package 0), no gate: counts only.**
- Ours: D1 x16 (240×50×192), v9 keys, `--mpicount`, 20 steps, at np 4, 16 and 64 (oversubscribed; counts don't depend on load).
- pimpleFoam with fair timing (`OF_TIMING_HYGIENE=1`): its x16 at np 4, 16 and 64, `--mpicount`, compared with `a055-k0p-m2` (stock).
  If its per-step collectives or messages differ by more than 2 %, the fair rows use the fair counts.
- It never overlaps any timing run of ours on host6 (there is none planned).

## 3. Predictions (before any run)
Primary = node share vs fair-timing pimpleFoam, against v11.1's fair row (strong 12.44 / 5.34 / 6.18 at 1e3 / 1e5 / 1e6; weak 11.07–11.17).

| point | v11.1 fair | v11b centre [range] | reasoning |
|---|---|---|---|
| strong 1e3 (compute) | 12.44 | 9.6 [8.6, 10.6] | compute-bound; follows the card: 14.67 (v7 fair) → 11.29 (v9a2), ×0.77 |
| weak (all p, compute) | 11.07–11.17 | 8.5 [7.6, 9.4], flat (max/min ≤ 1.03) | same factor ×0.77 |
| strong 1e5 (bandwidth) | 5.34 | 3.6 [3.0, 4.6] | ours' halo bytes per rank about ×1.25 (z faces ×1.5) and steps ×1.235 |
| strong 1e6 (latency) | 6.18 | 5.0 [4.2, 5.6] | messages per step about unchanged; steps ×1.235 (Δt −19 %) |
| Decision B, strong | PASS (1.16) | PASS, R(1e6)/R(1e5) ≈ 1.4 | P 0.85 |
| Decision B, weak | PASS (0.99) | PASS, ≈ 1.0 | P 0.9 |
| (2b) structure constants kept (within 5 %) | — | yes | P 0.7 (D1's x coarsening differs: 60 = 2²·3·5 per box) |
| (2a) every block ≤ 5 % before re-times | — | yes | P 0.6 (b8–b16 were up to 5.3 % in job 385, with shorter runs) |

## 4. Decision B (unchanged rule, ADR-0009 amendment 3)
- R(1e6) ≥ 1 and R(1e6)/R(1e5) ≥ 0.85, strong and weak, on the injection network.
- Applied to the primary (fair) row and to the raw-bytes sensitivity. The stock row is reported too.

## 5. Order
1. On your OK: queue (2a) and (2b).
2. The protected `bench/model` PR (D3).
3. `results/v11b/v11bproj.py`, which must reproduce v11.1 bit for bit with v11.1's inputs.
4. Records: the calibration, the counts, and `o017-layout-projection-v11b`.
5. v11b reported next to v11.1 with the deltas, labelled PROJECTED.
6. Ledger and T-020 lines.

## Addendum (07:26 UTC, before any run; msg to orch)
- §2b: pimpleFoam's count re-run is dropped. `a055-k0p-m2` already measured pimpleFoam x16 with `OF_TIMING_HYGIENE=1` (fair timing);
  its "stock" label meant stock GAMG. v11b uses its counts, as v11.1 did.
- §2b ours: (22 − 12)/10 per step, as in `a055-k0p-m2`, plus `poisson.mg_max_cycles=1` runs. Multigrid sends per cycle =
  (2-cycle − 1-cycle)/3 per step; non-multigrid plan = 2·(1-cycle) − (2-cycle), measured, not assumed (Isend − 40).
