# a063-c3-vrms-desk-rescore (desk, laptop Python on existing profiles; no solver run; 2026-12-14)

**Question.** A-063 C3 (external re-audit): the face statistic's v'² at the cell centres was interpolated linearly in the variance. The fix
(PR #196) interpolates v_rms linearly instead, then squares it. How much does that move compare.py's errors on the v9 confirmation runs
(the inputs of `scorecard-v9-d1-levers-ofhyg-a2`)?

**Inputs.** `profiles.dat` and `profile_face.csv` of the v9 runs D1-395b (base, 60×50×48), D1-395r (refined, 90×76×72) and D1-590
(hold-out, Re_τ 590), copied from lab-2's `results/v9conf`. DNS: `cases/channel395/reference/data` and `data-590` (590 with `--re-target 590`).
Main's `compare.py`, full domain (no halves).

**Method.** `c3_rescore.py RUNDIR 2 RE_TARGET REFDIR` recomputes the face v'² from the raw face sums by the old rule and by the new one.
The old rule reproduces each run's `profile_face.csv` to 1.9e-9, 3.4e-9 and 2.9e-9 (max rel). Output: `c3_rescore.out`.

**Result.** Only ε_{v_rms+} moves:
| run | old rule | rms rule | change |
|---|---|---|---|
| D1-395b | 0.0713 | 0.0719 | +0.0006 |
| D1-395r | 0.0443 | 0.0446 | +0.0003 |
| D1-590 | 0.0446 | 0.0448 | +0.0002 |

The other four quantities are unchanged at 4 decimals. For scale: v9a2's v_rms+ bar is 0.1961, against ε + kσ 0.0797.
These are not gate verdicts. The gates are re-run with C1 and C3 together once Aniruddh decides the CFL target (orch 12:53 UTC).
