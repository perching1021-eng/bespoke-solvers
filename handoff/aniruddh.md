_Updated: 2026-12-13 14:14 UTC (aniruddh's agent)_

## Overnight plan (orch 13:27 UTC): synchronous network stack, item by item; v10 projection last; morning handoff
Self-wake: CronCreate job, every 15 min ("work tick"). Lab jobs go through `results/queue/pending/` on d1, lab-2 and lab-4. Job scripts are in `results/a025/jobs/`. Never use the laptop for runs.

| item | task | state | evidence |
|---|---|---|---|
| A-039 stage 1: correction interpolated into the ghosts | A-039 | **PR #137, waiting for orch to merge** | bitwise vs gi off and **vs main** (job 370, `a039-pr137-vs-main-bitwise`); Isend −10.1 %/step at x16 np 8 (`a039-stage1-ghost-interp`) |
| A-038 node-aware placement (default on) | A-038 | **PR #139, review** | bitwise (lab-4 369, lab-2 376b/376d incl. FFT 1x2x4); off-node 8 vs 16 of 32 (virtual nodes); 28 vs 98 of 192 at 48/node ASSUMED (`a038-node-blocks`) |
| A-040 warm start, same stage a step earlier | A-040 | **REJECTED** (done) | median residual ratio 0.547 vs 0.12 needed (`a040-step1-probe-rejected`); kb PR #138 (auto-merge); probe code on branch `aniruddh/A-040-probe`, not merged |
| A-042 fused reductions | A-042 | **gates running** | mpicount Allreduce 7 → 4/rank/step (lab-2 job 376); test 3h bitwise; restart_test now FP64-mg (376c: FP64 2e-15, mixed ~1e-11 = FP32 flips), ctest job 377b queued; accuracy: d1 378 C1-395b DONE (fetched to results/a042-acc/C1-395b), lab-2 377 C1-395r and lab-4 379 C1-590 running |
| A-041 stage 2: 2-deep ghosts, one exchange per sweep | A-041 | **validating** (d1 job 380) | branch `aniruddh/A-041-ca-smooth` (ff53a43, on top of A-039); key `poisson.mg_ca_smooth` default off; test_mg 3i (16 modes bitwise), restart_test mg-ca-smooth |
| A-043 agglomeration groups of 16 | A-043 | not started (low value: score 0) | — |
| v10 projection | — | last | recipe = v9's (`o017-layout-projection-v9`: v9proj.py, decision B's 8 cells, compute-only ratio, counts vs mpicount) |

## Next steps
1. **A-042.** When 377 and 379 finish:
   - fetch C1-395r (lab-2) and C1-590 (lab-4) into `results/a042-acc/`;
   - run `python3 .collab/coord/runs/2026-12-13-aniruddh-a036-c1-confirmation-noise029/scripts/eval_a037.py results/a042-acc` (laptop, analysis only);
   - pair with R2's `eval/summary.json` (PASS/PASS/PASS);
   - if all gates pass: flip the default `poisson.reductions_fused` to true, record, PR.
2. **A-041.** Read `results/queue/logs/380-X-a041-check-d1.log` on d1.
   - Needed: 3i PASS, `restart.bin` IDENTICAL on 5 layouts × 2 builds, and mpicount per step.
   - Then default on, record, PR (stacked on #137).
3. **v10**, then the morning handoff.

## Lessons tonight
- `-Wshadow` with warnings as errors bit twice: test locals named `r` and `o`. Check outer names before shipping.
- An absolute restart_test bound on a mixed-precision multigrid is dominated by FP32 rounding flips. Compare rounding-level changes with an FP64 multigrid.
