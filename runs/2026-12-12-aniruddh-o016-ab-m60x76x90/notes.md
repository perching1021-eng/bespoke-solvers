# Run: o016-ab-m60x76x90 (O-016 accuracy A/B)

**Question:** with `time.pressure_stages=last` (one Poisson solve per RK3 step, Le & Moin 1991), guess `previous` or `zero`, is every
ADR-0003 quantity within $2\sigma_\text{comb}$ of the `all` run `o009-ours-60x76x90-v1`, and does the ADR-0003 gate pass? These are
the task's pre-registered criteria. A third run, `all` on the same build and machine, shows how far two `all` runs differ.

**Setup:**
- 60×76×90, from the scorecard restart (`results/o009/s1/restart.bin` + `restart.txt`, md5 in the job's `in.md5`), `time.cfl` 1.0,
  steps 18923, `stats.start` 1183, every 12: the same step plan as `o009-ours-60x76x90-v1`. 4 ranks × 1 thread each.
- Build b243259 (PR #56), Release, `-march=native`, on `aniruddh-lab-12900k-2` (queue job 225-X, slot X). `previous` and `zero` ran
  together on P-cores 0–3 and 4–7, then `all` alone on 0–3. Accuracy only, no timing. Board sensor peak 96 °C (`clocks/`).
- The runs were first started on the laptop and stopped there at Aniruddh's request (no computational runs on the laptop); nothing
  from that partial attempt is used.
- Evaluation: `eval.py` (compare.py with halves; bar = scorecard v2's OpenFOAM errors + 0.01, $k = 2$). Output: `eval.md`.

**Result** (ε ± σ from the halves; reference `all` = `o009-ours-60x76x90-v1`):

| q | `all` (v1) | `all` rerun | `last`, previous | `last`, zero | $2\sigma_\text{comb}$ (previous) |
|---|---|---|---|---|---|
| $U^+$ | 0.0498±0.0021 | 0.0495±0.0016 | **0.0288±0.0034** | **0.0217±0.0003** | 0.0080 |
| $u'^+$ | 0.0905±0.0094 | 0.0934±0.0064 | 0.0749±0.0086 | **0.0451±0.0054** | 0.0255 |
| $v'^+$ | 0.0427±0.0025 | 0.0424±0.0020 | 0.0485±0.0049 | 0.0563±0.0066 | 0.0110 |
| $w'^+$ | 0.0578±0.0080 | 0.0584±0.0064 | 0.0657±0.0107 | **0.0774±0.0045** | 0.0266 |
| $-\overline{u'v'}^+$ | 0.0150±0.0059 | 0.0159±0.0031 | 0.0135±0.0057 | **0.0645±0.0031** | 0.0163 |
| $\mathrm{Re}_\tau$ (DNS 392.24) | 399.7 | 399.7 | 391.1 | 387.5 | |
| mean $\Delta t$ | 0.1736 (rerun) | 0.1736 | 0.1825 | 0.1826 | |

Bold: outside $2\sigma_\text{comb}$ of `all`. Every run passes the ADR-0003 gate. The tightest margin is `zero`'s $-\overline{u'v'}^+$:
$0.0708 \le 0.0823$.

For context, the 1.5× finer mesh 90×114×135 with `all` (`o014-ours-90x114x135`) gives $U^+$ 0.0213 and $\mathrm{Re}_\tau$ 388.5.

**Conclusion:**
- **The `all` rerun reproduces v1** to ≤ 0.003 on every quantity, with the same $\mathrm{Re}_\tau$. The reference is solid, and any shift
  larger than that comes from the setting.
- **`previous` fails the pre-registered A/B on $U^+$:** ε falls from 0.050 to 0.029, a shift of −0.021: 2.6 times the $2\sigma_\text{comb}$ tolerance (0.008), about $5\sigma_\text{comb}$ (corrected 2026-12-12 18:05 UTC; it read "2.6 $\sigma_\text{comb}$"). That is
  *towards* the DNS, as is $\mathrm{Re}_\tau$ (399.7 → 391.1).
  - The other four quantities are within $2\sigma_\text{comb}$. It passes ADR-0003 with a large margin.
  - The one-solve-per-step splitting changes the solution measurably at CFL 1.
  - It moves in the direction mesh refinement moves it (90×114×135: $U^+$ 0.021, $\mathrm{Re}_\tau$ 388.5). That does not by itself make
    it more accurate. A splitting error that cancels part of the coarse mesh's error is the same risk B.3b guards against.
- **`zero` is rejected.** Four quantities are outside $2\sigma_\text{comb}$, and $-\overline{u'v'}^+$ is 4× worse (0.015 → 0.065, near the bar).
- **`last` allows a 5 % larger mean $\Delta t$ at the same CFL** (0.1825 against 0.1736), a further 5 % off the cost per simulated time.
  That too is a sign that the flow it computes differs.
- **Verdict under the task's rule: not adopted as specified** (the A/B criterion fails, though not in the harmful direction).
  - Next, the cheapest discriminating experiment: the same pair at `time.cfl` 0.5 (job 240-X on lab-2). If the `last`–`all` shift halves
    with $\Delta t$, it is a temporal splitting error.
  - Adoption then needs orch's decision, with this record disclosed: accept a known $O(\Delta t)$ shift that happens to help on this mesh,
    or run `last` at a smaller CFL.
- Confidence: high for the shifts (the rerun shows run-to-run differences ≤ 0.003); the cause is open until the CFL 0.5 pair.
