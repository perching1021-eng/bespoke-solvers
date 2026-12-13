# Run: a054v2-check-d1 (A-054 v2, `poisson.mg_fp64_shift` = 2^-16: check against task A-054's acceptance rule)

**Question.** Does A-054 v2 (b71bc05, on A-053 96f2b99) meet the rule that v1 (2^-20, record a054-check-d1) missed? The rule is
unchanged: (a) bitwise on the scorecard meshes; (b) the ITEM 3 probe's p = 1e5 and 1e6 rows within 2x of FP64, with no divergence.
v2 and its predictions were pre-registered to orch at 2026-12-13 20:54 UTC, before this job:
- the FP64 level is predicted from the desk (`shift_loss.py` levels), which matched all six v1 cases;
- no scorecard level trips (smallest non-coarsest ratio 2^-15.2 at x16).

**Setup.** d1 lab job 456 (untimed), 20:55-20:59 UTC (`jobs/`). It is job 455's script, with the v2 commit and the probe at
p 1e3, 1e4, 3e4, 1e5 and 1e6.

**(a) Bitwise: PASS.**
- 16 of 16 restart.bin IDENTICAL, a054 v2 vs a053: stock, x4, x16 (160x50x192) and x16t (240x50x192) at np 1, 2 and 4 with the v7
  keys, plus all four levers at np 4.
- No hierarchy line names an FP64 level.
- run.json records `poisson_mg_fp64_shift` 1.52587890625e-05.

**ctest: 12/12 PASS.** That includes test 3l on all 10 test_mg layouts: the hand-off level exists on rank 0, the 2-cycle residual is
1.00x FP64's, the 1-rank difference is 0.0, and level 0 below the threshold gives the FP64 solver's result bitwise.

**(b) Probe: PASS.** Emulated weak problem 320xNyx384, Lx = 8 sqrt(p), np 4 on 2x1x2, V(2,1), zero guess:

| Ny | p | FP64 level (describe()) | FP64 2-cycle | mixed 2-cycle | ratio | FP64 10-cycle | mixed 10-cycle |
|---|---|---|---|---|---|---|---|
| 50 | 1e+03 | FP64 from level 4, mg_fp64_shift | 7.8706e-07 | 7.8704e-07 | 1.000 | 1.63e-13 | 1.63e-13 |
| 50 | 1e+04 | FP64 from level 2, mg_fp64_shift | 6.5490e-08 | 6.5482e-08 | 1.000 | 1.63e-14 | 1.63e-14 |
| 50 | 3e+04 | FP64 from level 1, mg_fp64_shift | 2.1811e-08 | 2.1810e-08 | 1.000 | 5.44e-15 | 5.44e-15 |
| 50 | 1e+05 | FP64: level 0 below mg_fp64_shift, mixed off | 6.5435e-09 | 6.5435e-09 | 1.000 | 1.63e-15 | 1.63e-15 |
| 50 | 1e+06 | FP64: level 0 below mg_fp64_shift, mixed off | 6.5436e-10 | 6.5436e-10 | 1.000 | 1.98e-16 | 1.98e-16 |
| 76 | 1e+03 | FP64 from level 3, mg_fp64_shift | 2.7347e-07 | 2.7348e-07 | 1.000 | 5.52e-14 | 5.53e-14 |
| 76 | 1e+04 | FP64 from level 2, mg_fp64_shift | 2.2830e-08 | 2.2837e-08 | 1.000 | 5.53e-15 | 5.56e-15 |
| 76 | 3e+04 | FP64 from level 1, mg_fp64_shift | 7.6032e-09 | 7.6113e-09 | 1.001 | 1.85e-15 | 1.88e-15 |
| 76 | 1e+05 | FP64: level 0 below mg_fp64_shift, mixed off | 2.2810e-09 | 2.2810e-09 | 1.000 | 5.64e-16 | 5.64e-16 |
| 76 | 1e+06 | FP64: level 0 below mg_fp64_shift, mixed off | 2.2810e-10 | 2.2810e-10 | 1.000 | 1.28e-16 | 1.28e-16 |
- Every FP64 level equals the desk prediction: Ny 50 at 4, 2, 1, 0, 0 and Ny 76 at 3, 2, 1, 0, 0.
- From p = 1e5 the weak problem's multigrid is FP64 throughout (mixed off), so it equals FP64 exactly.
- Before the fix (record item3-fp32-coarse-shift-probe): 1e6 gave 256x / 1331x and diverged, and 1e5 stalled from cycle 5.

**Verdict by the rule: A-054 v2 ACCEPTED.** It is bitwise on the scorecard meshes and restores FP64 convergence on the weak problem
at every p tested. It costs nothing on the desktop meshes.

**Consequence for the at-scale projection (task A-055 / v11).** On the weak problem the multigrid's bytes and FP32 compute become
FP64 on the levels named above, and on all of them from p of about 5e4 (Ny 50). v10 charges mixed-precision bytes there, so v11 must
charge FP64 for those levels.

`out/`: commit.txt, ctest.log, the test_mg logs, the probe outputs. `456-X-a054v2-check-d1.log`: the job log.
