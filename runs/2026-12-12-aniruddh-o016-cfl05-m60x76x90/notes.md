# Run: o016-cfl05-m60x76x90 (O-016: is the CFL-1 shift a time-splitting error?)

**Question:** at CFL 1, `time.pressure_stages=last` (guess `previous`) shifted ε$U^+$ by −0.021 and $\mathrm{Re}_\tau$ by −8.6 from
`all`, both towards the DNS (`o016-ab-m60x76x90`). Does the shift shrink when $\Delta t$ halves? That would make it a time-splitting
error. And is `all` itself time-converged at CFL 1?

**Setup:**
- Same restart (`o009` s1, md5 in `in.md5`), mesh and averaging plan as the CFL-1 pair. `time.cfl` 0.5 with twice the steps: 37846
  steps, `stats.start` 2366, every 24. That is the same 1478 samples over about the same simulated window: ~3060–3100 units at
  CFL 0.5, against ~3080–3230 at CFL 1.
- Build b243259 (#56), on `aniruddh-lab-12900k` (d1), queue job 240-X: `all` on P-cores 0–3 and `last`/`previous` on 4–7, together (one rank per physical P-core: Open MPI's `pe-list` counts hwloc cores, as the `--report-bindings` lines `core:L0`..`L7` show; an edit at 17:3x UTC that said otherwise was wrong and is reverted).
  Accuracy only. Moved to d1 from lab-2's queue because d1 was idle.

**Result** (ε ± σ from the halves; `eval.md`). Shift = `last` − `all` at the same CFL:

| q | `all` CFL 1 (v1) | `all` CFL 1 rerun | `last` CFL 1 | `all` CFL 0.5 | `last` CFL 0.5 | shift CFL 1 | shift CFL 0.5 |
|---|---|---|---|---|---|---|---|
| $U^+$ | 0.0498±0.0021 | 0.0495±0.0016 | 0.0288±0.0034 | 0.0480±0.0019 | 0.0453±0.0006 | −0.0207 | −0.0027 |
| $u'^+$ | 0.0905±0.0094 | 0.0934±0.0064 | 0.0749±0.0086 | 0.0866±0.0063 | 0.0913±0.0048 | −0.0185 | +0.0047 |
| $v'^+$ | 0.0427±0.0025 | 0.0424±0.0020 | 0.0485±0.0049 | 0.0411±0.0065 | 0.0419±0.0033 | +0.0061 | +0.0008 |
| $w'^+$ | 0.0578±0.0080 | 0.0584±0.0064 | 0.0657±0.0107 | 0.0619±0.0081 | 0.0541±0.0047 | +0.0073 | −0.0078 |
| $-\overline{u'v'}^+$ | 0.0150±0.0059 | 0.0159±0.0031 | 0.0135±0.0057 | 0.0176±0.0041 | 0.0145±0.0044 | −0.0024 | −0.0031 |
| $\mathrm{Re}_\tau$ | 399.7 | 399.7 | 391.1 | 399.1 | 398.0 | −8.6 | −1.1 |

At CFL 0.5, `last` is within $2\sigma_\text{comb}$ of `all` at the same CFL on every quantity. For $U^+$: 0.0027 against 0.0040. Against
the CFL-1 reference v1 it misses $U^+$ by 0.0001 (0.0045 against 0.0044). Every run passes ADR-0003.

**Conclusion:**
- **`all` is time-converged at CFL 1:** halving $\Delta t$ moves nothing beyond the noise ($U^+$ 0.050 → 0.048, $\mathrm{Re}_\tau$ 399.7 → 399.1).
  The scorecard's CFL-1 accuracy evidence stands.
- **`last`'s CFL-1 shift is a time-splitting error.** It shrinks about 8× ($U^+$ −0.021 → −0.003, $\mathrm{Re}_\tau$ −8.6 → −1.1) when
  $\Delta t$ halves: much faster than first order, so the error grows steeply near CFL 1. Its move towards the DNS at CFL 1 was error
  cancellation, not accuracy. **`last` at CFL 1 is rejected.**
- At CFL 0.5, `last` matches `all`. But twice the steps per simulated time costs more than the saved solves:
  - desktop timers (lab-2 job 230-X): stock np 4, $2 \times 21.4$ ms against 30.1 ms per unit of simulated time step;
  - at the target scale: 8 all-to-alls against 12.
- The open question is the largest accurate CFL. Job 250-X on d1 runs CFL 0.75 and 0.6.
- Confidence: high for "time-splitting error" (two Δt, same restart, both `all` runs agree). The steepness rests on two points.
