# Run: o014-ours-590-g60 (O-014, the 590 hold-out for the 60×76×90 scorecard mesh)

**Question:** with nothing retuned, does our solver at the 60×76×90 scorecard mesh's wall-unit policy meet the accuracy bar
on the held-out $\mathrm{Re}_\tau = 590$ case (ADR-0007 B.2)? It replaces `o001-ours-590-v1`, which used the 40×50×60 policy.

**Setup:**
- **Grid:** 90×114×135 per box, from the same wall-unit policy as O-001 (`grid_policy.py`, base 60 × 2·38, $n_{z,395}$ 90). Stretching ratio
  10.7028, as at 395.
- **Case:** `case.Ubulk` 0.21907, `case.re_tau_target` 590, `time.cfl` 1.0, WALE. Same keys as the main run, apart from the grid and
  the run length.
- **Stage 1 (spin-up):** laminar + noise, 21000 steps, to $t = 1332.5$.
- **Stage 2:** 200 units of buffer, then statistics every 32 steps over $t = 1534.0$–$3542.4$ (994 samples, 24.8 eddy turnovers);
  35020 steps.
- Both stages ran on `aniruddh-lab-12900k`: 8 MPI ranks on the P-cores (one per core, OpenMP using the core's two hyper-threads),
  queue slot P, build `results/build` = main aebcb5f. Script `run.sh` (queue job 110). The plan was fixed before the run, from
  `results/o001/run590.sh` scaled to the finer grid.
- The copied `run.json` has the desktop's network hostname replaced by its machine id (`results/redact_host.py`).

**Result** (compare.py against MKM 590, `--re-target 590`; ε ± σ from the halves):

| q | ε (60×76×90 policy) | σ | ε (40×50×60 policy, `o001-ours-590-v1`) |
|---|---|---|---|
| $U^+$ | 0.0484 | 0.0003 | 0.0713 |
| $u'^+$ | 0.1031 | 0.0037 | 0.0962 |
| $v'^+$ | 0.0384 | 0.0039 | 0.0421 |
| $w'^+$ | 0.0531 | 0.0054 | 0.0680 |
| $-\overline{u'v'}^+$ | 0.0231 | 0.0037 | 0.0302 |

- $\mathrm{Re}_\tau$ 616.6 (DNS 587.19; +5.0 %, previously 631.1, +7.5 %). $u'^+$ peak 2.633 at $y^+ = 12.7$.
- `bench/score.py` on a scratch manifest, main 0c2b247: **hold-out PASS**. Every quantity's $\varepsilon + 2\sigma$ is below the
  absolute 395 bar, for example $u'^+$ 0.110 against 0.189. The config diff from the main run is 10 keys, none disallowed.

**Conclusion:** the 60×76×90 policy passes the hold-out with margin.
- Four of five errors fall against the 40×50×60 policy, and $\mathrm{Re}_\tau$ gets closer to the DNS.
- $u'^+$ rises slightly (0.096 → 0.103). This is the same outer-layer under-prediction seen at 395, which a finer mesh no longer
  partly offsets (§4 of the T-020 report).
