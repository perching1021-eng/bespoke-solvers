# Run: a054-check-d1 (A-054 v1, `poisson.mg_fp64_shift` = 2^-20: check against the task's acceptance rule)

**Question.** Does A-054 v1 (50cebdc, on A-053 96f2b99), which runs in FP64 the multigrid levels whose x-z shift is below $2^{-20}$ of
$\max_j |b_j|$, meet task A-054's acceptance rule? The rule: (a) bitwise on the scorecard meshes; (b) the ITEM 3 probe's p = 1e5 and 1e6
rows within 2x of FP64, with no divergence.

**Setup.** d1 lab job 455 (untimed), 2026-12-13 20:48-20:52 UTC (`jobs/`). Builds -Werror a054 and a053. Full ctest on a054. restart.bin
after 40 steps, a054 vs a053:
- stock 40x50x48, x4 80x50x96, x16 160x50x192 and x16t 240x50x192, at np 1, 2 and 4 with the v7 keys;
- all four levers at np 4.

Then probe_mg_fp32.cpp (unchanged from record item3-fp32-coarse-shift-probe) linked against a054: the emulated weak problem
320xNyx384, Lx = 8 sqrt(p), np 4 on 2x1x2.

**(a) Bitwise: PASS.**
- 16 of 16 restart.bin IDENTICAL.
- No hierarchy line names an FP64 level.
- run.json records `poisson_mg_fp64_shift` 9.5367431640625e-07.

**(b) Probe: NOT MET.**

| Ny | p | FP64 from level | FP64 2-cycle | mixed 2-cycle | ratio | FP64 10-cycle | mixed 10-cycle | before the fix (2-cycle ratio / 10-cycle) |
|---|---|---|---|---|---|---|---|---|
| 50 | 1e4 | 4 | 6.5490e-08 | 6.5481e-08 | 1.000 | 1.63e-14 | 1.62e-14 | 1.000 / 1.62e-14 |
| 50 | 1e5 | 3 | 6.5435e-09 | 6.5545e-09 | 1.002 | 1.64e-15 | 1.67e-15 | 1.002 / 3.80e-12 |
| 50 | 1e6 | 1 | 6.5436e-10 | 1.3201e-09 | **2.017** | 1.98e-16 | 2.58e-15 | 256 / 3.2e+10 (diverged) |
| 76 | 1e4 | 4 | 2.2830e-08 | 2.2838e-08 | 1.000 | 5.53e-15 | 5.66e-15 | 1.000 / 5.93e-15 |
| 76 | 1e5 | 2 | 2.2810e-09 | 2.3147e-09 | 1.015 | 5.64e-16 | 7.84e-16 | 1.013 / 1.86e-13 |
| 76 | 1e6 | 0 (mixed off) | 2.2810e-10 | 2.2810e-10 | 1.000 | 1.28e-16 | 1.28e-16 | 1331 / 5.6e+07 (diverged) |

- The fix removes the divergence everywhere and the stall at 1e5.
- At Ny 50, p 1e6, only level 0 stays FP32. Its ratio is $2^{-19.7}$, about 4 bits of the shift, and the 2-cycle residual is
  2.017x FP64's: just over the 2x rule. **By the rule, v1 is not accepted.** The next step is a new pre-registered iteration
  (threshold $2^{-16}$), not a reading of 2.017 as "about 2".
- The desk prediction of the FP64 level (`shift_loss.py` levels, $2^{-20}$) matched the measured level in all six cases.

**ctest: 11/12, solver_m2 FAIL** on 4 of 10 test_mg layouts (1,1,2; 1,1,6; 2,1,2; 4,1,2). This is a test bug. Test 3l required
`fp64From() > 0` on every rank, but a rank whose chain ends early (agglomerated away) correctly reports -1, because it never visits
those levels. On every layout the 2-cycle residual is 1.00-1.03x FP64's, the 1-rank difference is 0.0, and the "level 0 below"
case is bitwise FP64. The test is fixed in v2: rank 0 only.

`out/`: commit.txt, ctest.log, the test_mg logs, the probe outputs. `455-X-a054-check-d1.log`: the job log.
