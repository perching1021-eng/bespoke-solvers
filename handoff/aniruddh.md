_Updated: 2026-12-13 17:59 UTC (aniruddh)_

## Now (overnight; STOP 01:30 UTC, orch places `.collab/coord/STOP`)
### 1. Scorecard v8 CANDIDATE = D1 (60x50x48) + momentum.reciprocal (Aniruddh's REPLACE via orch 17:19; lab priority; headline stays v7)
- The D0 v8 jobs were stopped at 17:23 (log line). Draft #150 is closed.
- **Spec:** DRAFT #152 (box_cells [60,50,48], sha c5c499156873). Never merge it.
- **A-049 opt-in PR #151:** orch reviews and merges. The build is d8b53e4 (branch `aniruddh/v8-d1-preview` = main 505b3bc + 3ce2381).
  - Card rule: build the card only if merged main's `solvers/ bench/ cases/` equal d8b53e4's (`git diff --quiet`).
- **Pre-registration:** `results/v8d1/prereg-v8d1.md`, sent 17:26.
- **Gates (lab-2):** 426 base, 427 refined 90x76x72, 428 the 590 on 90x76x72. Noise 0.34, the key on. Output is in lab-2's `results/v8d1conf/`.
  - 421–423 stopped at the tree check before any run (lab-2 lacked 3ce2381).
  - Fetch with `results/v8d1/fetch_conf.sh D1-395r D1-590` into `results/v8d1/conf/`. B.1 preview: `results/v8d1/preview_base.sh`.
  - 427 done 17:54: **B.3b PASS** (u'+ −0.0189; all errors fall), Re_τ 388.6. 428 (590) running since ~17:55; then 416 (A-049 ens #3) queued behind it.
  - **426 done 17:32: B.1 PASS** (w'+ 0.0851/0.1447, v'+ 0.0904/0.1961), Re_τ 394.5, window-mean Δt 0.22868 (both in the predicted ranges). 427 started 17:33.
- **Timing:** d1 424, lab-4 425 (step 0 + timing, VARIANT mgf2m7rcp).
  - Perf dirs are on each lab: `results/wt-v8d1/results/bench/perf-<MACHINE>-m60x50x48-mgf2m7rcp`, plus `results/v8d1perf-{d1,m4}/`.
  - Fetch with `results/v8d1/fetch_perf.sh [d1|m4]` (small text files only) into `results/v8d1/perf-d1|perf-m4/`.
  - Step 0 PASSED on both (all-to-all calls 0). 424/425 DONE 17:49, fetched. pimpleFoam controls −0.08 % / +0.06 %: v6's series stands.
  - **3 stock points fail the 5 % spread** (d1 np2 7.0 %, np4 6.5 %; lab-4 np4 7.3 %; ~5–9 s runs + d1 throttling) → NOT CLAIMABLE as measured.
  - **ONE stock re-time OK'd by orch 17:58**: running as 431 (d1) / 432 (lab-4) since 18:00 (429/430 stopped at a short-sha tree-check bug, no runs). Output `results/v8d1retime-{d1,m4}/` + perf dir `...-mgf2m7rcpr`; then pass
    `--ours-retimed-stock-d1 <dir> --ours-retimed-stock-m4 <dir>` to build_manifest_v8d1.py (added). Fail → card NOT CLAIMABLE, no further re-time.
  - x16 np 4 +11 % / +14 % slower than predicted (momentum share 0.35 at x16 np 4 vs 0.16 in job 407): disclosed as a miss.
- **Card:** `python3 results/v8d1/build_manifest_v8d1.py`. It scores with `--spec results/wt-spec-d1/...`.
  - Notes skeleton: `results/v8d1/notes.md` (fill the *_TBD markers). Disclosures as in the prereg, including D0 "reduced, not removed".
  - Register `scorecard-v8-candidate-D1-recip`, then message orch.
### 2. Parked, after the card ("or not at all" per orch)
- A-049 ensemble #3 (416, parked on lab-2).
- A-050 ctest recheck (419, parked on lab-2; fix 19090ea).
- A-048 discriminator (420, parked on d1; the refined AMD run went NaN at CFL 1.0).

### 3. Done meanwhile
- PR #153 (kb, docs-only, auto-merge): division-free card measured, shortlist row 9 + O-020 status, half-residual dead end.

## Morning handoff draft: `results/morning/draft.md`
