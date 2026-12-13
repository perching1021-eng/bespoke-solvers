_Updated: 2026-12-13 16:57 UTC (aniruddh)_

## Now (overnight plan, Aniruddh via orch; STOP 01:30 UTC, orch places `.collab/coord/STOP`)
- **O-020 done** (record `o020-finer-scorecard-mesh`; tables sent to orch 16:25 and 16:54).
  - D1 (nx 60): REMOVED. Pooled u'+ −0.0036; B.3b 3/3 face and centre.
  - D0 (nx 50): REDUCED. Pooled +0.0050; B.3b 3/3.
  - Δt was a miss both times (the CFL is not x-limited).
  - Hypothetical headlines: D0 ≈ 11.0×, D1 ≈ 8.3×, against v7 15.4×. Aniruddh decides. Nothing more queued for O-020.
- **A-049** (division-free momentum, `momentum.reciprocal`, branch `aniruddh/A-049-reciprocal-rhs` 3ce2381; record `a049-division-free-momentum`):
  - Timing PASSED: `momentum` −64.7 %, step −22.3 % (lab-4 job 407).
  - Accuracy: 408 (d1) and 410 (lab-4) done. A 2-realisation preview is inside every tolerance. 409 (lab-2) runs after A-048's 406.
  - When 409 is done:
    1. `bash`-fetch it like the others into `results/a049/fetch/a049-n029/C1-395b-rcp`;
    2. run `python3 results/a049/eval_a049.py results/a049/fetch a049 rcp`;
    3. add the result to the record;
    4. open the code PR with the body in the scratchpad draft (`pr-a049.md`, placeholders RECIP_DIFF_LINE and ACC_LINE);
    5. ask orch to review.
  - Job 412 (d1) tests why recip vs default differs by 1e-10 after 40 steps (hypothesis: FP32 multigrid rounding flips; mg double and FFT should give ≤ 1e-12).
- **A-050** (projection and RK update, stacked on A-049, 185e83b): job 411 (lab-4) is the check plus timing d/r/b. Kill if the step gain over A-049 alone is < 3 %. Accuracy runs (both keys) only if ≥ 3 % and A-049's accuracy passes.
- **A-048** (AMD SGS, 50004b4): check 405 PASSED. The C2-pair probe 406 is running on lab-2. Evaluate it like O-020 (base C2-395b-amd, refined C2-395r-amd in `results/a048-n030`). Kill if B.1 or B.3b fails, or Re_τ rises by > 0.5 % on refinement.

## Morning handoff (01:30 UTC): draft in `results/morning/draft.md` (v10, O-020 table, merged #140–#149, shortlist top 5, probe table, open items)

## Hosts and queues
- d1 = host, lab-2 = host2, lab-4 = host4 (`results/remote.txt`).
- The queue runs `results/queue/pending/` in name order once load < 1.0. Logs are in `results/queue/logs/<job>.log` and `.rc`.
