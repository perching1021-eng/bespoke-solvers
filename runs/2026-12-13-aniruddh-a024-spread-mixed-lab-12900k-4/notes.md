# Run: a024-spread-mixed-lab-12900k-4 (A-024 shift test: FP32 multigrid cycles against the FFT spread runs)

**Question** (orch, 23:16 UTC): is `poisson.mg_precision=mixed` (FP32 V-cycles from the FP64 residual, FP64 update; #77) shift-free?
It is tested with the spread design of A-012: at least 3 full-window mixed runs on different trajectories against the 4 FFT spread runs,
and every Welch $|t| < 2$.

**What:** queue job 164 on `aniruddh-lab-12900k-4` (lab-4). Script `164-X-a024-spread-mixed-m4.sh`, log `job-164.log`.
- Build: main **228e534** (with A-023), ctest 12/12.
- Three full-window runs at the same time: np 5 (P-cores 0-4), np 2 (5-6) and np 1 (7). Different rank counts give different round-off,
  so the trajectories differ.
- All from the scorecard restart (`in.md5`), in o009's window (18923 steps, stats.start 1183, every 12), time.cfl 1.
- Multigrid at the ADR-0009 operating point (`mg_guess zero`, `mg_tol 0`, `mg_max_cycles 2`) with `mg_precision=mixed`.
- Each run is evaluated against `o009-ours-60x76x90-v1` and the ADR-0003 gate (`eval.py`, output `eval.md`). `errors.json` is in each run
  directory.

**Result:**
- **Single runs:** all three are within $2\sigma_\text{comb}$ of the reference on every quantity and PASS ADR-0003. $\mathrm{Re}_\tau$ is
  400.1 / 399.7 / 399.0.
- **Spread test** (`spread.py` → `spread.md`):

| comparison | largest $\lvert t \rvert$ | verdict |
|---|---|---|
| **mixed (3, job 164) vs FFT (4 spread runs): the adoption test** | **0.51** ($w'^+$) | **every $\lvert t\rvert < 2$: PASS** |
| mixed (4, + job 163's run, `a024-acc-pair-lab-12900k-4`) vs FFT (4) | 0.54 | PASS |
| context: FP64 multigrid at 2 cycles (4: jobs 314 + 163) vs FFT (4) | 0.98 | PASS |
| mixed (4) vs FP64 multigrid (4) | 2.00 ($w'^+$: mixed 0.0585, FP64 0.0553, FFT 0.0575) | at the threshold |

- **Reading:**
  - Mixed is as close to FFT as FP64 multigrid is, and closer on $\varepsilon_{w'^+}$.
  - The one $|t|$ of 2.00 is between the two multigrid variants. They sit on opposite sides of the FFT mean, with a small spread in the
    mixed group (sd 0.0008).
  - With 6 quantities × 4 comparisons, one $|t| \approx 2$ at 3–4 samples per group is within chance. It is not a shift from the FFT
    reference, which is the test.

**Caveats:**
- 3 (or 4) samples per group, as in A-012.
- Job 163's runs are on b02603a's tree. The mixed arithmetic is the same; A-023 changed no results.
