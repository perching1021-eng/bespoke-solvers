# A-033 (scorecard v6) step 0: untimed checks of the pre-registration (task A-033)

**Build.** main 4ce3d82 (`solvers/` = A-030 + A-031 + A-032 on top of v5's b428d5a) on d1, lab-2 and lab-4, from `a033.bundle`. Each is a
fresh Release build with `-DCH395_WARNINGS_AS_ERRORS=ON`, 0 warnings. ctest: 12 of 12 pass on all three machines (`a033s0-*/ctest.log`).
**A-034 is not in v6:** by the accepted inclusion rule it had to be adopted and merged before step 0; it is in review (#109, rounding-level).

**Machine configuration** (pre-registered, v5's): `run.grid_alpha_s=5e-7`, `run.grid_beta_s_per_byte=4.7e-10`, `run.dims=auto`, v5's mg keys;
the new keys at their defaults (`poisson.mg_smooth_fused=true`, `mg_fuse_min_bytes=4194304`, `mg_restrict_fused=true`, `projection_fused=true`).

**Auto picks** (3-step runs from laminar). Every pick equals v5's (`a029-v5-step0-lab-12900k`), as pre-registered:

| point | d1 | lab-4 | lab-2 | v5 |
|---|---|---|---|---|
| stock np 1 / 2 / 4 | 1x1x1 / 2x1x1 / 2x1x2 | same | — | same |
| x4 np 1 / 2 / 4 | 1x1x1 / 1x1x2 / 2x1x2 | same | — | same |
| x16 np 1 / 2 / 4 | 1x1x1 / 1x1x2 / 2x1x2 | same | — | same |
| h590 90x114x135 np 5 | 1x1x5 | — | — | 1x1x5 |
| acc 60x76x90 np 3 | 1x1x3 | 1x1x3 | 1x1x3 | 1x1x3 |
| ref2 90x114x135 np 5 | — | 1x1x5 | 1x1x5 | 1x1x5 |

(d1 and lab-4 pick the acc/ref2 sizes on grids from `make_grid.py`; picks depend on the sizes only. lab-2 uses the gates' own grids.)

**Gate identity.** v5 build (`build-a029`, main 4a55a18) vs v6, on each gate's own configuration and machine, 100 steps, `restart.bin` compared
with `cmp`. Same split across machines as v5's step 0 (the restart files live there):

| gate | machine | configuration | result |
|---|---|---|---|
| acc | lab-2 | 60x76x90, np 3, explicit 1x1x3, from `o016/in/restart.bin` | **IDENTICAL** |
| ref2 | lab-2 | 90x114x135, np 5, explicit 1x1x5, from `o014ref2/s1` | **IDENTICAL** |
| h590 | d1 | 590 grid, np 5, explicit 1x1x5, Ubulk 0.21907, from `o014h590/s1` | **IDENTICAL** |

**Defaults are what changed.** v6 defaults vs v6 with the four new keys off (run.json confirms `poisson_mg_smooth_fused`,
`poisson_mg_restrict_fused`, `poisson_projection_fused` false), acc configuration, 100 steps: **IDENTICAL**.

**So, by the pre-registration:** v4's gate records (`a025-v4-acc-60x76x90-lab-12900k-2`, `a025-v4-ref2-90x114x135-lab-12900k-2`,
`a025-v4-h590-90x114x135-lab-12900k`) carry over to v6 unchanged, as they did to v5. Timing waits for orch's check of this record.

Files: job scripts and the shared include, each machine's job log, build and ctest logs, `commit.txt`, and the pick/identity run folders
(`run.json`, `log.txt`, stdout; restart binaries left out).
