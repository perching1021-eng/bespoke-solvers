# Run: scorecard-v6-a033 (scorecard v6: v5 + A-030 + A-031 + A-032, all bitwise identical, replicated on 2 machines, A-033)

**Question:** Main 4ce3d82 adds three bitwise-identical byte cuts to v5's configuration: A-030 (the multigrid smoother's red-black sweep
pair in one pass), A-031 (the residual restricted row by row, with no fine residual array) and A-032 (the projection in fewer passes).
A-034 (WALE under omp simd) is left out by the inclusion rule, because it changes results at rounding level. Is v6 still CLAIMABLE, and
does each point move as predicted?

**Setup** (pre-registered in A-033, approved by orch 2026-12-13 05:29 UTC; timing of the exact 4ce3d82 build, orch 06:15 UTC):
- `python3 bench/score.py --manifest manifest.json`, with `bench/score.py` and the spec unchanged since v2 (spec v1 sha256:97270f69751e;
  no commit touches `bench/score.py` or `bench/eval/` since 4a55a18). `card.txt` is the output, `card.json` the `--json` form, and
  `build_manifest.py` builds the manifest (v5's builder with the timing lines changed).
- **gates:** v4's records (`a025-v4-acc-60x76x90-lab-12900k-2`, `a025-v4-h590-90x114x135-lab-12900k`,
  `a025-v4-ref2-90x114x135-lab-12900k-2`), reused because step 0 (`a033-v6-step0-lab-12900k`) showed, for each gate's configuration and
  machine, the same grid and a bitwise-identical `restart.bin` (v5 build-a029 against v6 build-a033). The card's §1–§2b are
  byte-identical to v5's.
- **perf:** ours `a033-v6perf-lab-12900k` (d1 job 336) and `a033-v6perf-lab-12900k-4` (lab-4 job 185), VARIANT mgf2m6. pimpleFoam: v5's
  series (d1 v2 jobs 130/137; lab-4 job 210), confirmed by the pre-registered control in each perf record (x16 np 4, 3 + 3 runs; d1
  −0.33 %, lab-4 +0.22 % against ±3 %; both series stand).
- **dt:** ours 0.174837 (the accuracy run's), pimpleFoam 0.2. **§4:** not in the card, as in v3–v5. The multigrid projection is
  `o017-layout-projection-v8c`.

**Result:**
- accuracy PASS | holdout PASS | refinement PASS | perf+replication PASS (2 machines, disagreement 2 %, limit 25 %) → **CLAIMABLE**.
- **Headline** (x16, np 4), cost per eddy turnover: **1.72×** on `aniruddh-lab-12900k` and **1.76×** on `aniruddh-lab-12900k-4`
  (v5: 1.51× and 1.54×). The pre-registered expectation was about 1.72× and 1.76× (range 1.68–1.79×).

| size | np | speedup v6, d1 | v6, lab-4 | v5, d1 | v5, lab-4 | step v6/v5, d1 | lab-4 | predicted |
|---|---|---|---|---|---|---|---|---|
| stock | 1 | 0.95 | 0.95 | 0.92 | 0.91 | 0.964 | 0.964 | about 0.96–0.97 |
| stock | 2 | 0.88 | 0.87 | 0.83 | 0.83 | 0.946 | 0.945 | about 0.96–0.97 |
| stock | 4 | 0.78 | 0.79 | 0.75 | 0.76 | 0.958 | 0.965 | 0.960 |
| x4 | 1 | 1.10 | 1.09 | 1.06 | 1.06 | 0.970 | 0.967 | (between np 1 and 4) |
| x4 | 2 | 1.17 | 1.16 | 1.12 | 1.12 | 0.963 | 0.967 | (between) |
| x4 | 4 | 1.18 | 1.20 | 1.12 | 1.14 | 0.947 | 0.948 | 0.949 |
| x16 | 1 | 1.32 | 1.27 | 1.25 | 1.21 | 0.948 | 0.952 | 0.947 |
| x16 | 2 | 1.61 | 1.61 | 1.47 | 1.46 | 0.909 | 0.909 | (between) |
| x16 | 4 | **1.72** | **1.76** | 1.51 | 1.54 | **0.880** | **0.874** | **0.877** |

- Every pre-registered point lands within ±2 % of its prediction, on both machines. The three cuts multiply as their component ratios
  said (A-030 0.945 × A-031 0.964 × A-032 0.963 at x16 np 4, all measured on lab-4).
- The stock size is still slower than pimpleFoam at np 2 and 4 (0.78–0.88). The cuts help it least, because it is the smallest per
  rank. The headline is quoted at x16, as pre-registered since v2.
- Speedups above are this card's. Nothing outside this card is a speedup claim.

**Record fix (2026-12-13 20:05 UTC, ITEM 4 of the external review).** `card.json` was 0 bytes as recorded (the local copy too). It was
regenerated from the same inputs: `bench/score.py` and `bench/eval/spec.json` at v6's main 4ce3d82 (worktree), this `manifest.json`,
and `acc/`, `h590/`, `ref2/` = the `errors.json` of v4's gate records named above. The run's text output is **byte-identical** to
`card.txt` (cmp), so `card.json` is the `--json` form of this card: spec 97270f69751e, overall PASS, claimable, replicated. No verdict,
number or gate changed.
