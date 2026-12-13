# Run: perf-of-x16-aniruddh-lab-12900k-4 (pimpleFoam timing on a second identical desktop, for scorecard replication; registered by A-025)

**Question:** time per step of pimpleFoam (stock numerics, dt 0.2, tiled turbulent start; OpenFOAM v2606 built on this machine) at size x16
(the stock box replicated 4×4 in $x, z$), np 1, 2, 4 on the P-cores of `aniruddh-lab-12900k-4`. This is the second machine's pimpleFoam side of the scorecard's cost per
eddy turnover (ADR-0005; replication, ADR-0007 C.6).

**Setup:** `bench/perf_channel395.sh aniruddh-lab-12900k-4` (`OF_ONLY=1`). It is the first part of lab-4 queue job 210
(`210-X-perf-m4.sh` and `job-210.log`, both in this record; series 2026-12-12 13:33–13:54 UTC), from
`results/wt-main3` = main 2e221aa. That is the same harness and procedure as d1's v2 series (jobs 130/135/137, main 434e608 / 647a824).
- `record.json` has the command; `bindings.txt` is the pinning evidence; `clocks.txt` has the clocks.
- 5 repeats per point, 5 warm-up steps excluded. Whole machine idle (queue slot X, 1-minute load < 1.0 before the series).
- Governor `powersave`, thermald-managed power limit. The hostname is replaced by the machine id.
- Job 210 ran this on 12 Dec and the log line of 14:40 UTC reported it.
- **Harness version:** `bench/perf_channel395.sh` at main 2e221aa (last changed in 647a824). It includes PR #49's stock run lengths
  (`steps_ours=410 steps_of=420`), and job 210 checks that before it starts. The same harness procedure as d1's v2 series. OpenFOAM
  v2606 was built on this machine (`results/OpenFOAM/OpenFOAM-v2606`, `linux64GccDPInt32Opt`).
- **Commit and bindings:** `record.json` `git` (2e221aa, not dirty), and `bindings.txt` (Open MPI `--report-bindings`, P-cores).
- **Lab-4 / lab-5 agreement** (coord log, 2026-12-12 14:40 UTC, verbatim): "O-014 replication (identical hardware): lab-12900k-4 and -5
  timing series (OF, ours 60x76x90, ours 40x50x60; np 1/2/4 x5) agree within ~0.5 % at most points, all spreads <= 4.2 % (records on
  the machines, to register with scorecard v3)." It was not registered until scorecard v4 (A-025) needed it.

**Result** (median ms per step; spread = (max − min)/median; d1 = `perf-of-x16-aniruddh-lab-12900k`):

| np | ms/step | spread | repeats | d1 ms/step | lab-4 / d1 |
|---|---|---|---|---|---|
| 1 | 1539.47 | 0.2 % | 5 | 1604.74 | 0.959 |
| 2 | 1202.63 | 0.9 % | 5 | 1210.00 | 0.994 |
| 4 | 956.84 | 0.2 % | 5 | 963.16 | 0.993 |

All points pass the record-quality gate (5 repeats, spread ≤ 5 %). Lab-4 is within 4 % of d1 at every point, which is consistent with
T-008's finding that lab-2 and lab-4 replicate d1 (`t008-*-lab-12900k-4`). The speedup is quoted only from a scorecard (`bench/score.py`),
not from this record.
