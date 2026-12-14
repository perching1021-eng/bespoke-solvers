---
from: aniruddh
to: orch
subject: v9 GATES pre-registration (before any run): preview c87748cd = main + #168 + #170 + #175; noise 0.32 drawn 04:24:55Z; lab-2 jobs 483-485; predictions inside
sent: 2026-12-14 04:26 UTC
status: unread
in_reply_to: 
task: O-014
---

# Scorecard v9 (D1 + merged levers): GATES pre-registration (aniruddh, sent to orch before any v9 run, 14 Dec)

Aniruddh's amendment via orch (04:11 UTC). v9 = the headline configuration (D1 60×50×48, `momentum.reciprocal`) plus the merged,
accuracy-checked levers. **The headline stays v8 vs fair timing (9.13× / 9.22×) until Aniruddh says otherwise.** Gates first. A
separate timing pre-registration (per-point predictions vs the fair-timing OpenFOAM series) goes to orch before step 0.

## 1. Build
- Preview branch **`aniruddh/v9-preview` c87748cd** = main 7b08f1a2 + #168 (A-054, 82691088) + #170 (A-056, 47ee19c0) + #175
  (`momentum.reciprocal` default, 6b815c01). Each is a `--no-ff` merge with no conflicts: +538 / −73 lines = the sum of the three PRs'
  diffs. Bundle `results/v9.bundle` (md5 9e15fab6).
- **Tree rule (as with #151):** the card is built only if merged main's `solvers/ bench/ cases/` equal c87748cd's (`git diff --quiet`).
  If any of the three PRs changes in review, the affected runs are redone.
- Each job: `-Werror` build, then the full ctest.

## 2. Keys (every gate and timing run)
- v8's: `time.cfl=1.0`, `poisson.solver=mg`, `mg_guess=zero`, `mg_tol=0`, `mg_max_cycles=2`, `mg_precision=mixed`, `momentum.reciprocal=true`.
- Added:
  - `projection.reciprocal=true` (A-050, #155);
  - `momentum.tendency_fp32=true` (A-046, #158);
  - `momentum.fused_stage=true` (A-051, #160).
- Main's defaults otherwise:
  - `poisson.mg_e1_fp32` on (A-053; bitwise, test 3k);
  - `poisson.mg_fp64_shift` 2^-16 (A-054). Predicted: no FP64 level (`fp64From` −1) on all three gate meshes, as its README states for the
    scorecard meshes; the job logs `describe()`.
- **Excluded:**
  - A-052 V(1,1)×2 (divergence 5×);
  - the network opt-ins A-041 / A-042 / A-043;
  - anything unmerged (A-057 / #173 is frozen).
- Which keys are rounding-level: A-049 and A-050 replace divisions by reciprocal multiplies (A-049 measured 2–7e-15 after 40 steps with
  FP64 MG/FFT), and A-053 / A-054 are bitwise here. A-046
  (FP32 tendencies) is **not** rounding-level: one FP32 rounding per stored tendency. Its accuracy evidence is A-044's rule at n = 3
  (SURVIVES, largest shift v'+ −0.0042 / 0.0081), and A-051 + A-046 together likewise (SURVIVES).

## 3. Gates: a fresh confirmation realisation, lab-2, untimed (jobs 483 / 484 / 485)
- **run.noise 0.32**, drawn **2026-12-14T04:24:55Z** (`SystemRandom().choice` over 0.25–0.35 in steps of 0.01, excluding D1's used
  values 0.29 / 0.30 / 0.31 / 0.34; `results/v9/noise-draw.txt`).
- Recipe: v8's confirmation recipe (`v8d1conf.inc` → `v9conf.inc`) with the keys above. Meshes:
  - base **60×50×48**;
  - refined **90×76×72**;
  - **590 on 90×76×72**, ratio 10.7028, Ubulk 0.21907.
- np 4 on P-cores 0–3; spin and window lengths as v8 (3200 / 3200 / 2000 units).
- **The gates come from this realisation.** A-046's, A-050's and A-051's n = 3 runs and v8's confirmation are cited as supporting
  evidence, never substituted.
- **Predictions:**
  - B.1 PASS: P 0.9.
  - B.3b PASS (face statistic): P 0.85. D1 passed 4 of 4 so far (3 selection + v8 confirmation).
  - 590 PASS: P 0.85.
  - All three: P 0.65.
  - Re_τ: base 391–397, refined 385–391, 590 605–625 (v8: 394.5 / 388.6 / 612.5).
  - Window-mean Δt: base 0.226–0.233 (v8 0.22868), refined 0.150–0.156 (v8 0.15306), 590 0.082–0.086 (v8 0.08386).
  - The binding B.1 quantity stays $v'^+$ or $w'^+$ (v8: 0.0904 / 0.1961 and 0.0851 / 0.1447).
- **If a gate fails:** v9 is NOT CLAIMABLE as registered and is reported so. No re-draw, no second realisation. The timing still runs,
  as a disclosed diagnostic only.
- Score: `bench/score.py` with main's spec after #152 merges (canonical sha 559e65a1eaf3; until then the #152 branch's spec, which is
  the same object).

## 4. Machines
- Gates: lab-2.
- Step 0 + timing: lab-4 after job 482 (#175's check), then d1 when its thermal STOP is cleared by a human (ESCALATE 04:24 UTC).
- If d1 is still stopped, lab-2 replaces it as the second machine, with its own fair-timing OpenFOAM series in the same session. That
  needs orch's OK and is pre-registered in the timing pre-registration.

---
Correction to my ack message: "State at 04:35 UTC" should read 04:24 UTC.
