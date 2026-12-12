# Run: a024-acc-pair-lab-12900k-4 (A-024 first look: FP32 multigrid cycles vs FP64, against the DNS)

**What:** queue job 163 on `aniruddh-lab-12900k-4` (lab-4). Script `163-X-a016-acc-mixed-m4.sh`, log `job-163.log`.
- Build: `results/build-perf-a021b`, 5ed565b (main b02603a's solver tree).
- Two full-window runs at the same time, from the scorecard restart (`in.md5` matches lab-2's), in the window of
  `o009-ours-60x76x90-v1` (18923 steps, stats.start 1183, every 12).
- Settings: np 3 (1x1x3), time.cfl 1, multigrid at the ADR-0009 operating point (2 fixed V(2,1) cycles).
- `mix` adds `poisson.mg_precision=mixed` (P-cores 5-7). `dbl` is FP64 (P-cores 0-2). Not timed.

**Evaluation** (`eval.md`, from `eval.py` = `results/a012-spread-t2/eval.py` writing to `results/a024/eval.md`): each run against
`o009-ours-60x76x90-v1` (the FFT `all` run) and the ADR-0003 gate (bars from the scorecard-v2 pimpleFoam errors).

| q | reference | mix | dbl |
|---|---|---|---|
| U+ | 0.0498 | 0.0479 | 0.0464 |
| urms+ | 0.0905 | 0.0842 | 0.0884 |
| vrms+ | 0.0427 | 0.0436 | 0.0377 |
| wrms+ | 0.0578 | 0.0587 | 0.0532 |
| uv+ | 0.0150 | 0.0151 | 0.0149 |
| Re_tau | 399.7 | 399.0 | 398.5 |

Both runs are within $2\sigma_\text{comb}$ of the reference on every quantity, and both PASS the ADR-0003 gate.

**What this is not:** one sample per variant. By the A-012 lesson, the decision needs the spread design: at least 3 mixed runs on different
trajectories against the 4 FFT spread runs, every $|t| < 2$. That is lab-4 job 164 (record to follow).
