# o017-layout-projection-v11b (A-072): projection v11b, PROJECTED, network ASSUMED

- **What:** v11.1 (`o017-layout-projection-v11-1`) recalibrated on v9, per Aniruddh's HUMAN DECISION 2 of 16 Dec (relayed by orch at
  07:06, 07:10 and 07:16 UTC). **PROJECTED, network ASSUMED (O-002 open), node size 48 ASSUMED.**
- **Pre-registered** before any v11b run, code or number: `prereg-v11b.md` (to orch 07:22 UTC, addendum 07:26, orch's OK 07:28).
- **Changed from v11.1, nothing else:**
  1. ours' compute calibration on D1 blocks (box 60×50×48), lab-4 job 543, main f2e2835a with the v9 keys and the three A-071 keys
     (the path #213 made the default, proven bitwise in `2026-12-16-aniruddh-a071-defaults-bitwise-host6`);
  2. ours' Δt 0.229784532 (`a063-regate-v9keys`), was 0.283915126;
  3. D1 geometry: weak reference block 120×96 (2×2 boxes) with A-064's legal-q rule, strong reference mesh 7680×50×6144 (128×128
     boxes), multigrid spans from `v11b_span.py` (`v11b_span.json`);
  4. the multigrid structure constants refitted on host6 job 021's counts (`v11b_counts.py`, `structure_constants.json`);
  5. the primary row is node share vs fair-timing pimpleFoam (×0.954, `item1-ofhyg-retime-d1`), the headline baseline since 14 Dec.
- **Model:** `bench/model/geometry.py` as v11.1 ran it (A-064), with the constants above as script inputs. #215 (protected, D3; merged
  by orch 08:15 UTC as e8ca69a3, canonical spec sha 559e65a1eaf3 → 29935b805245) puts the same constants and the code's halo plan into
  `bench/eval/spec.json`. Main's `geometry.py` after #215 differs from the copy v11b runs only in `for_kind` (a per-kind reference; the
  script sets the reference per kind itself) and `calibrate`'s single-record `a0` (v11b calibrates on long − short pairs): no formula
  v11b evaluates changed.
- **Script:** `v11bproj.py` (sha256 c7391bff9323…), run on the laptop on 16 Dec at 09:03 UTC: desk Python, no solver runs. With
  `V11B_MODE=v111` it reruns v11.1's inputs and asserts v11.1's 16 rows × 7 points bit for bit (`v111repro.log`: PASS).

## Inputs and their records
| input | where | result |
|---|---|---|
| calibration (timing) | lab-4 job 543, slot X, np 4 on 2×1×2, pinned, `setarch -R`, 60 s pre-burn per long run, 5 rounds (block order reversed in even rounds), median round per block; long − short | `cal-m4/`: 69 records (45 long, 15 re-time, 9 short), rc 0, 07:47–09:03 UTC; 7 of 9 blocks in the fit (b32, b36 excluded by the spread rule, below) |
| counts | host6 job 021, slot P, D1 x16 (240×50×192) on q×q, np 4/16/64 (oversubscribed; counts only), 1 and 2 cycles × 12 and 22 steps, `--mpicount` | `counts-h6/` |
| spans | `v11b_span.py` | strong 1.0–1.069, weak 1.0 |
| pimpleFoam | unchanged from v11.1 (calibration, `a055-k0p-m2` counts, exposure 1.137, networks) | — |

## Multigrid structure constants (pre-registration §1.4)
- The busiest rank's multigrid sends and bytes per cycle are the measured point-to-point sends minus the step's own halo plan, which
  is the code's (10 exchanges, 10 edge and 12 face field-planes; `solver_comm_plan` pins it), divided by 6 cycles: v11.1's method.

| np | grid | MG sends / cycle (busiest) | v11.1 model | ratio | MG bytes / cycle (busiest) | v11.1 model | ratio |
|---|---|---|---|---|---|---|---|
| 4 | 2×1×2 | 124.0 | 125.8 | 1.015 | 1 019 610 | 1 083 750 | 1.063 |
| 16 | 4×1×4 | 130.0 | 133.8 | 1.029 | 589 205 | 586 500 | 0.995 |
| 64 | 8×1×8 | 134.0 | 137.8 | 1.028 | 392 000 | 357 000 | 0.911 |

- **Verdict: refitted** (bytes outside 5 % at np 4 and np 64; the pre-registered P 0.7 for "kept" missed). Least squares, same
  functional form: 5.8643 messages per cycle × level × neighbour (was 5.89), 3.2857 per agglomeration stage (was 4.0), 24.641 B per
  face cell (was 25.5).
- After the refit, np 64's busiest-rank bytes are still ×1.136 the model. orch asked (07:52 UTC) for a sensitivity row with that
  residual applied at p ≥ 64, Decision B on it: row 4. The residual grows with np, so the real under-count at 1e5–1e6 may be larger.
- One finest-level FP32 phi exchange runs between the two cycles of each solve (the first cycle starts from a zero guess): 4 messages
  per solve at every np, 87 200 / 44 000 / 22 400 B mean at np 4 / 16 / 64. The model charges it inside the per-cycle constants.

## Results (R = pimpleFoam / ours, cost per unit simulated time)
PROJECTED, network ASSUMED, node size ASSUMED. Suffix of the dominant term of ours: strong is compute to $10^4$, bandwidth at
$3\cdot10^4$–$10^5$, latency from $3\cdot10^5$; weak is compute throughout.

| row | strong $10^3$ / $3\cdot10^3$ / $10^4$ / $3\cdot10^4$ / $10^5$ / $3\cdot10^5$ / $10^6$ | weak (all $p$) | Decision B strong; weak |
|---|---|---|---|
| **v11b primary: node share, vs fair-timing pimpleFoam** | **9.66 / 8.85 / 6.17 / 5.69 / 4.33 / 4.58 / 5.06** | **8.59–8.64** | **PASS (1.17); PASS (1.00)** |
| v11.1, the same row | 12.44 / 11.37 / 7.58 / 7.18 / 5.34 / 5.72 / 6.18 | 11.07–11.17 | PASS (1.16); PASS (0.99) |
| change v11b / v11.1 − 1 | −22.3 / −22.1 / −18.6 / −20.7 / −18.9 / −19.9 / −18.1 % | −22.3 to −22.7 % | |
| v11b raw bytes, fair (sensitivity) | 9.52 / 8.69 / 5.82 / 5.32 / 3.10 / 3.58 / 3.72 | 8.24–8.60 | PASS (1.20); PASS (0.98) |
| v11b ours' MG bytes ×1.136 at $p \ge 64$, fair (sensitivity, orch 07:52) | 9.52 / 8.66 / 5.97 / 5.46 / 4.16 / 4.43 / 4.94 | 8.39–8.44 | PASS (1.19); PASS (1.00) |
| v11b node share, vs stock tutorial timing | 10.11 / 9.25 / 6.41 / 5.86 / 4.40 / 4.61 / 5.07 | 8.97–9.02 | PASS (1.15); PASS (1.00) |
| v11.1 primary (node share, vs stock) | 13.02 / 11.87 / 7.87 / 7.40 / 5.42 / 5.76 / 6.19 | 11.55–11.66 | PASS |
| v11b fair, pimpleFoam k0(p) log-linear | 9.73 / 9.10 / 7.14 / 8.25 / 10.04 / 14.94 / 20.96 | 8.82–9.63 | (not gated) |
| v11b fair, pimpleFoam k0(p) power law | 9.76 / 9.32 / 8.39 / 12.84 / 24.30 / 49.20 / 91.69 | 8.95–14.20 | (not gated) |

- Decision B (ADR-0009 amendment 3: $R(10^6) \ge 1$ and $R(10^6)/R(10^5) \ge 0.85$, injection network) **passes on all four gated rows,
  strong and weak**, including the MG-bytes ×1.136 sensitivity.
- The whole change from v11.1 is about −18 % to −23 %, the same size as the card's v7 → v9a2 change at matched accuracy (14.67× → 11.29×
  vs fair timing, ×0.77): v9 makes ours faster per step but D1 has 1.5× the cells of v7's box and a 19 % smaller Δt, and pimpleFoam is
  unchanged. Every v11b point stays well above 1.
- Per point (reference tiling, levels, agglomerations, messages, bytes): `proj.md`.

## Against the pre-registration
Primary row (node share, vs fair-timing pimpleFoam), from `prereg_check.md`:

| prediction (v11.1 fair → v11b centre [range]) | v11b | verdict |
|---|---|---|
| strong $10^3$: 12.44 → 9.6 [8.6, 10.6] | 9.66 | in range |
| weak, all $p$: 11.07–11.17 → 8.5 [7.6, 9.4], flat (max/min ≤ 1.03) | 8.59–8.64, max/min 1.006 | in range, flat |
| strong $10^5$: 5.34 → 3.6 [3.0, 4.6] | 4.33 | in range, above the centre (+20 %) |
| strong $10^6$: 6.18 → 5.0 [4.2, 5.6] | 5.06 | in range |
| Decision B strong: PASS, $R(10^6)/R(10^5)$ ≈ 1.4 (P 0.85) | PASS, 1.17 | PASS as predicted; the ratio missed (1.17, v11.1 1.16) |
| Decision B weak: PASS, ≈ 1.0 (P 0.9) | PASS, 1.00 | as predicted |
| structure constants kept within 5 % (P 0.7) | refitted (bytes 1.063 at np 4, 0.911 at np 64) | MISSED |
| every block ≤ 5 % before re-times (P 0.6) | b32 5.65 %, b36 13.95 %, d1x16 5.33 % over | MISSED |

- The ratio miss: $10^5$ fell −18.9 %, much less than the −33 % the centre assumed (bandwidth-bound there, I expected D1's larger z
  faces to cost ours more), so the strong curve keeps v11.1's shape (1.17 against 1.16) instead of steepening. The centres at $10^3$,
  $10^6$ and weak were within 4 %.

## Deviations and disclosures
1. **Job 542 stopped, job 543 ran instead.** 542's long runs lasted 7.4–9.6 s, under the pre-registered ≥ 10 s (v9 is faster than the
   ×0.85 assumed). I stopped only 542's own process tree and queued 543 with ~12 s long runs (step counts from 542's round 1); orch
   accepted it at 07:52 UTC. 542's partial output is kept on lab-4 as `v11bcal-m4-stopped542` and is used for nothing.
2. **The addendum's count split was wrong and was replaced before any v11b number.** The addendum took the non-multigrid plan as
   2·(1-cycle) − (2-cycle) and found 7 exchanges per step. That linear split absorbs the inter-cycle exchange above into the "plan"; the
   code's plan is 10 exchanges (CI's `solver_comm_plan` failed on the first #215). The constants were refitted with v11.1's method
   instead (code's plan, (2-cycle − plan)/6).
3. **The sensitivity factor is 1.136, not orch's 1.124:** 1.124 came from the superseded split; 1.136 is np 64's measured bytes over
   the refit model. Told to orch at 08:02 UTC.
4. **pimpleFoam's count re-run was dropped** (addendum 07:26): `a055-k0p-m2` already ran with fair timing (`OF_TIMING_HYGIENE=1`).
5. **Weak calibration set:** v9's construction keeps blocks up to 4 boxes per rank. With D1's 60-cell box that is d1x16 (exactly 4
   boxes per rank at np 4) and includes b96 (3.2 boxes), which v11 dropped with its 40-cell box.
6. **Smoke test before the end of job 543:** at ~08:10 UTC I ran a copy of the script on 543's first two rounds with 542's long runs
   standing in for the short runs, to test the code path only (outputs in the session scratchpad, never quoted). It found one bug,
   fixed before the real run: the v10 regression's sends/bytes ratios iterated over v11b's block list (with d1x16) instead of v10's.
   The v11.1 bit-for-bit reproduction passes after the fix.
7. **Spread rule outcome (pre-registered rule applied as written):** after the 5 main rounds b32 (5.65 %), b36 (13.95 %) and d1x16
   (5.33 %) were over 5 % and were re-timed once (5 new rounds, the re-time stands). After the re-time d1x16 was 3.88 % (kept, its
   re-time rounds 6–10 used), b32 6.81 % and b36 12.19 % (excluded from the fit). 7 of 9 blocks remain, exactly the pre-registered
   minimum. b36's 10 long rounds look bimodal (7.92–8.09 ms and 8.30–9.12 ms per step); not diagnosed. The other blocks: b8 3.18,
   b12 2.78, b16 4.65, b48 3.30, b64 0.89, b96 2.92 %.
8. **Post-hoc check, not pre-registered and not gated:** with b32 and b36 put back (median of their 5 main rounds), only strong
   $3\cdot10^4$ moves (5.69 → 5.84, +2.6 %); every other point of the primary and Decision B are unchanged. So the exclusions do not
   drive the result. (Session-scratchpad run; the script differs from `v11bproj.py` only in `rounds_of`.)
9. **Clocks:** `cal-m4/clocks.txt` is lab-4's thermal log over the whole series (one copy; it was the same file in every record). The
   job ran in slot X with the machine to itself (1-minute load < 1.0 before the series).
10. **k0 for ours:** all-reduces per step from the calibration records' mpicount totals, about 7 per step (as host6's counts).

## Files
- `prereg-v11b.md`, `v11bproj.py`, `v111repro.log`, `proj.md`, `proj.json`, `run.log`
- `v11b_counts.py`, `structure_constants.json`, `counts-h6/` (host6 job 021: per-run `mpicount.json`, grids, stdout, job log)
- `v11b_span.py`, `v11b_span.json`
- `cal-m4/` (lab-4 job 543: per-run `record.json`, `spread-main.txt`, `spread-retime.txt`, job log, grids md5, clocks)
- `scripts/` (job scripts 021, 542, 543)
