# A-045: skip stage 2's projection (`time.pressure_stages=13`, opt-in). Step −18.2 % as predicted; **KILLED on accuracy** (pre-registered rule)

Branch `aniruddh/A-045-skip-stage-projection`, b61af7b. Projections at RK3 stages 1 and 3 only. Stage 2 uses stage 1's pressure gradient;
stage 3 projects with $(\alpha_2 + \alpha_3)\Delta t = 7/15\,\Delta t$. Pre-registration (task body, before any run): adopt as an option if
no gate quantity shifts beyond the ensemble rule and the step falls by at least 12 %; otherwise reject. Prediction: step −18 % (×1.22),
$\varepsilon_{U^+}$ shift ≈ −0.004 (about 0.2 of O-016 `last`'s splitting error), probability 0.4.

## Correctness and speed (lab-4, job 401; job 397 stopped at its commit pin: the bundle's main was 8fb25f5 = a674e2a + kb/ only)
- Build with warnings as errors; ctest **12/12**. test_m3 skip2 (np 1 and 1x2x2): 2 projections per step, div U at round-off, bulk held,
  decomposition agrees with 1 rank to 1.7e-15.
- Default path: `restart.bin` after 40 steps, branch default vs main 8fb25f5 **IDENTICAL** (v7 keys, stock np 4).
- Step time, C1 base 40×50×48, np 4 on P-cores 0–3, 1505 steps (5 warm-up), ABBA × 3 (6 runs each):
  - `all`: median **4.659 ms** (4.614–4.768), Poisson share 0.557, 3 projections per step;
  - `13`: median **3.810 ms** (3.775–3.874), Poisson share 0.455, 2 projections per step;
  - **step 13 / all = 0.818 (−18.2 %)**; predicted −18 %. The ranges do not overlap.

## Accuracy: 3 realisations against the five CFL-1.0 realisations R1–R5 (A-044's rule, unchanged)
Runs: v7 recipe (R2's keys and `go()`), CFL 1.0, `run.noise` 0.30 d1 (398), 0.29 lab-2 (399), 0.31 lab-4 (400), untimed. Windows
2946–3345 time units (R4/R5: 3494 / 3270; same rule). Config diffs against R2 checked in each run.json: `time.pressure_stages 13`,
`run.noise`, grid path. Face statistic, compare.py against pimpleFoam o007 (own $u_\tau$), B.1 via `bench/score.py`.

| q | R1–R5 mean | 13: n030 / n029 / n031 | mean shift / tolerance $2\sqrt{s^2/3 + s^2/5}$ | |
|---|---|---|---|---|
| $U^+$ | 0.0532 | 0.0415 / 0.0389 / 0.0422 | **−0.0124 / 0.0033** | KILL |
| $u'^+$ | 0.0582 | 0.0603 / 0.0638 / 0.0600 | +0.0031 / 0.0037 | ok |
| $v'^+$ | 0.0726 | 0.0747 / 0.0843 / 0.0764 | +0.0058 / 0.0081 | ok |
| $w'^+$ | 0.0802 | 0.0813 / 0.0890 / 0.0848 | +0.0048 / 0.0111 | ok |
| $\overline{u'v'}^+$ | 0.0218 | 0.0193 / 0.0198 / 0.0193 | **−0.0023 / 0.0013** | KILL |
| $\mathrm{Re}_\tau$ | 400.77 | 396.03 / 394.57 / 396.21 | **−5.17 / 1.50** | KILL |

B.1 passes in all three. Mean $\Delta t$ 0.292 (all: 0.284–0.288).

## Double-check (before calling it failed)
- The separation is complete, not marginal: every `13` run has $\mathrm{Re}_\tau$ 394.6–396.2 against 399.5–402.1 for R1–R5, and $U^+$
  error 0.039–0.042 against 0.051–0.056.
- The +3 % larger $\Delta t$ does not explain it: A-044 measured −1.5 in $\mathrm{Re}_\tau$ for +20 % $\Delta t$, which scales to about −0.2.
- So it is the splitting error of the skipped projection. It moves $\mathrm{Re}_\tau$ toward the DNS (392.2) and lowers the $U^+$ error,
  as O-016 `last` did (−8.6, −0.021). That is error cancellation, which is why the rule is two-sided. It is about 0.6 of O-016's shift,
  against the predicted 0.2: **the prediction missed by 3×.**

## Verdict: **REJECTED** (pre-registered rule: U+, uv+ and Re_τ shift beyond the ensemble)
- Derived, no run: at matched accuracy it does not pay. To bring the $\mathrm{Re}_\tau$ shift inside the tolerance (factor 3.5), the CFL would
  have to fall to about 0.66 if the error scales as $\Delta t^3$ (O-016's shrank 8× from CFL 1 to 0.5). That is 1.5× the steps against
  ×0.82 per step: net ×1.24 slower.
- Branch kept, not merged (no PR): the knob changes the physics at the production CFL.

Files: `n030/ n029/ n031/` (profiles, run.json, restart.txt), `eval/` (compare outputs, cards, summary.json), `scripts/` (jobs 397–401,
`a045.inc`, `eval_a045.py`), `job-401.log`.
