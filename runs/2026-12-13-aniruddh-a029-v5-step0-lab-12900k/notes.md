# A-029 (scorecard v5) step 0: untimed checks of the pre-registration (task A-029)

**Build.** main 4a55a18 (`solvers/` = b428d5a: A-026 + A-028) on d1, lab-2 and lab-4. Each is a fresh Release build with
`-DCH395_WARNINGS_AS_ERRORS=ON`: 28 objects, 0 warnings. ctest: 12 of 12 pass on all three machines.

**Machine configuration** (pre-registered): `run.grid_alpha_s=5e-7`, `run.grid_beta_s_per_byte=4.7e-10`, with `run.dims=auto` and v4's mg keys.

**Auto picks** (3-step runs from laminar). Every pick equals the pre-registered table:

| point | d1 | lab-4 | pre-registered |
|---|---|---|---|
| stock np 1 / 2 / 4 | 1x1x1 / 2x1x1 / 2x1x2 | same | same |
| x4 np 1 / 2 / 4 | 1x1x1 / 1x1x2 / 2x1x2 | same | same |
| x16 np 1 / 2 / 4 | 1x1x1 / 1x1x2 / 2x1x2 | same | same |
| h590 90x114x135 np 5 | 1x1x5 | — | 1x1x5 |
| acc 60x76x90 np 3 (lab-2) | 1x1x3 | — | 1x1x3 |
| ref2 90x114x135 np 5 (lab-2) | 1x1x5 | — | 1x1x5 |

**Gate identity.** v4 build a43b709 vs v5, on each v4 gate's own configuration and machine, 100 steps, `restart.bin` compared with `cmp`:

| gate | machine | configuration | result |
|---|---|---|---|
| acc | lab-2 | 60x76x90, np 3, explicit 1x1x3, from `o016/in/restart.bin` | **IDENTICAL** |
| ref2 | lab-2 | 90x114x135, np 5, explicit 1x1x5, from `o014ref2/s1` | **IDENTICAL** |
| h590 | d1 | 590 grid, np 5, explicit 1x1x5, Ubulk 0.21907, from `o014h590/s1` | **IDENTICAL** |

**So, by the pre-registration:** v4's gate records (`a025-v4-acc-60x76x90-lab-12900k-2`, `a025-v4-ref2-90x114x135-lab-12900k-2`,
`a025-v4-h590-90x114x135-lab-12900k`) carry over to v5 unchanged. The timing jobs wait for orch's review of the pre-registration.
