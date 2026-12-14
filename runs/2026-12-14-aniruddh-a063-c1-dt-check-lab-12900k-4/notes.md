# a063-c1-dt-check (lab-4 = aniruddh-lab-12900k-4, queue job 529, 2026-12-14 12:47–12:51 UTC)

**Question.** A-063 (batch C of the external re-audit): does the C1a `Channel::cfl()`, pimpleFoam's per-cell Courant number, move Δt as the
desk prediction says? Are the tests that must fail before the fix failing? Is the default config (fixed Δt) still bitwise?

**Builds.** Branch `aniruddh/A-063-batch-c-numerics` @ f60a486b03; main @ 70a808a3ba; "pre" = the branch's tests on main's sources.
All Release, `-Werror`, gcc 15, Open MPI. Script: `529-X-a063-check-m4.sh` (uses `results/a061/check.sh`); log: `job529.log`.

**Results.**
| check | branch | main / pre |
|---|---|---|
| ctest | 14/14 | pre fails `solver_m3` (the new m3-cfl) and `solver_outputs` (C3; max rel 1.2e-3) |
| restart.bin, D1 60×50×48, 40 steps, default keys (fixed Δt), np 1 / np 4 | IDENTICAL / IDENTICAL | |
| restart.bin, same, v9 keys (`time.cfl=1.0`), np 1 / np 4 | DIFFERS / DIFFERS (expected: C1 changes Δt) | |
| Δt after one step from the v9 D1-395b spin-up field (Δt₀ 0.25458198042401908), v9 keys, np 1 and 4 | 0.236220910 (desk 0.236220910483872) | 0.255040372 (desk 0.255040371986488) |

So at `time.cfl=1.0`, **Δt falls by 7.38 %** (0.236220910 / 0.255040372 − 1) on this field. The desk prediction (numpy, the same field)
matches to the 9 digits that `run.json` keeps. On that field the CFL number is 0.998203 by main's definition and 1.077728 by C1a's.

**Not a timing run.** The same log gives 40-step `time_per_step_s` 5.535 ms (branch) and 5.548 ms (main) at np 4. That was an incidental
measurement, with no spread control, and it is not a claim.

**Status.** orch held the gate re-runs at 12:53 UTC: the CFL target under the corrected definition is Aniruddh's decision. This record
is the evidence for the Δt effect only. PR #196.
