_Updated: 2026-12-13 17:19 UTC (aniruddh)_

## Now (overnight; STOP 01:30 UTC, orch places `.collab/coord/STOP`)
### 1. Scorecard v8 CANDIDATE on D0 (Aniruddh's request via orch 16:35 UTC; lab priority; headline stays v7)
- Pre-registration sent 17:01 UTC (`results/v8/prereg-v8.md`). Spec: DRAFT PR #150 (box_cells 50x50x48, sha 6cccb21b032d). Do NOT merge it.
- Gates, the confirmation realisation (run.noise 0.26), lab-2:
  - 413 base: done. B.1 PASS, Re_τ 398.3, window dt 0.25175.
  - 414 refined 75x76x72, then 415 the 590 on 75x76x72: running.
  - Fetch into `results/v8/conf/D0-395b|D0-395r|D0-590` (profile*.csv, run.json, restart.txt) from lab-2's `results/v8conf/`.
- Step 0 PASSED (d1 + lab-4: picks 1x1x1/1x1x2/1x1x4 as in v7, no all-to-alls, ctest 12/12).
- Timing: d1 job 417, lab-4 job 418 (controls pre: −0.1 % / +0.05 %). Perf dirs are on each lab under `results/wt-v8/results/bench/perf-<MACHINE>-m50x50x48-mgf2m7`, plus `results/v8perf-{d1,m4}/` (ofctl, step 0).
  - Fetch the perf dirs to `results/v8/perf-d1/` and `results/v8/perf-m4/`.
  - Then run `python3 results/v8/build_manifest_v8.py` (it scores with `--spec results/wt-spec-v8/...`).
  - Then write notes (v7's structure plus disclosures), register `scorecard-v8-candidate-D0`, and message orch.
### 2. Probes (lab-2 after the gates, d1 after its timing)
- **A-049:** timing passed (record `a049-division-free-momentum`); the rounding question is settled (job 412). Accuracy 408 and 410 are done, in tolerance (n = 2 preview). The 3rd is job **416** on lab-2 (renumbered from 409). Then `python3 results/a049/eval_a049.py results/a049/fetch a049 rcp` → record, then the code PR (body draft in the scratchpad `pr-a049.md`), then the kb branch `aniruddh/A-049-results-kb` (worktree `results/wt-kb-a049`).
- **A-050:** timing passes (−4.4 % over A-049). The ctest failure was a test-config bug, fixed in 19090ea; recheck job **419** on lab-2.
- **A-048:** the refined AMD run went NaN at t ≈ 644–855 (CFL 1.0). Discriminator job **420** on d1 after 417: AMD CFL 1/0.5 and a WALE control. Under the spec, refinement cannot change time.cfl.

## Morning handoff draft: `results/morning/draft.md`
