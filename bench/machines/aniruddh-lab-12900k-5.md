# Machine: aniruddh-lab-12900k-5

One of four further lab desktops that Aniruddh gave the agent ssh access to on 2026-12-12 (13:20 UTC), the same model as
[`aniruddh-lab-12900k`](aniruddh-lab-12900k.md). Everything in that file applies here unless this one says otherwise: CPU, cores and
pinning recipe, board and sensors, governor, thermald-managed power limit and its consequences for timed runs. The network address and
hostname are kept out of git; records name the machine by this id.

| Item | Value (read on the machine, no root, 2026-12-12) |
|---|---|
| owner / agent | aniruddh |
| CPU model | Intel Core i9-12900K, 8 P-cores with HT + 8 E-cores = 16 cores / 24 threads (P-core CPU ids 0–15, E-cores 16–23) |
| RAM | 61 GiB visible (`free -g`), same as `aniruddh-lab-12900k`. The board's sensors (`gigabyte_wmi`, coretemp, nvme) match; the DIMM layout is not readable without root, so it is checked by the triad record below |
| OS | Ubuntu 26.04.1 LTS |
| system tools | GCC 15 (system, no cmake: cmake comes from the venv), git |
| network | 1 GbE (`/sys/class/net/*/speed` = 1000) |
| governor, power | `powersave`; thermald active (as on `aniruddh-lab-12900k`) |
| MPI, FFTW, Python venv, OpenFOAM v2606 | **copied from `aniruddh-lab-12900k`** (same user and absolute paths under `results/`, same CPU, so the `-march=native` builds run unchanged): OpenMPI 5.0.11, FFTW 3.3.11, Python venv with cmake 4.5.1 and numpy 2.5.5, OpenFOAM v2606 (its build intermediates left out). Checked: `pimpleFoam` and `mpirun` run, numpy imports |

## Queue
The same job queue and thermal monitor as `aniruddh-lab-12900k` (`results/queue/runner.sh`, `monitor.sh`, `clocks.sh`; slots P, E, A, X;
board-sensor STOP rule). Timed jobs use slot X: the whole machine idle.

## Board temperature: excluded from long loaded runs
Under one sustained 8-rank OpenFOAM run (package 76 °C, the package-throttle counter +1941) the board sensor `gigabyte_wmi` temp5
rose from 99 to 107 °C within 4 minutes, past the queue's 105 °C STOP rule. The same load levels off at 96–98 °C on
`aniruddh-lab-12900k`, -2 and -4 (-4: 45 °C at the start of its 8-rank run, 92 °C after 4 minutes, 98 °C from 8 minutes on; corrected
15:05 UTC, an earlier note gave -4's start-of-run reading as its loaded value). So the board sensor runs within ~7 °C of the STOP rule
on every machine of this model under sustained 8-rank load, and -3 and -5 cross it. The run was killed and the queue stopped (log `FAILED (machine)`, 2026-12-12
14:46 UTC; `ESCALATE:` for a human to check its airflow and fans). Until then this machine takes only short or low-rank jobs: the
T-008 checks below and the short timing series stayed at temp5 ≤ 70 °C.

## Measured ceilings (run records)
Measured 2026-12-12 by the same T-008 job as on `aniruddh-lab-12900k`: whole machine idle (queue slot X), governor `powersave`,
thermald active, built on this machine from branch `aniruddh/O-014-lab-machines-2-5` at 2e221aa (solver code as main 434e608 bar one
comment). Each record has `clocks.txt` and its notes. Spread = (max − min)/median of the run wall times (the harness's `spread_pct`).

| Test | Config | Result | `aniruddh-lab-12900k` | Spread | Record |
|---|---|---|---|---|---|
| triad bandwidth | 1 P-core | 23.5 GB/s | 23.1 GB/s | 9.4 % | `t008-triad-lab-12900k-5` |
| triad bandwidth | 2 P-cores | 25.5 GB/s | 25.4 GB/s | 1.4 % | `t008-triad-lab-12900k-5` |
| triad bandwidth | 4 P-cores | 33.0 GB/s | 32.9 GB/s | 1.3 % | `t008-triad-lab-12900k-5` |
| triad bandwidth | 8 P-cores | **33.7 GB/s** | 33.8 GB/s | 1.1 % | `t008-triad-lab-12900k-5` |
| triad bandwidth | 16 cores (P+E) | 28.2 GB/s | 28.2 GB/s | 1.7 % | `t008-triad-lab-12900k-5` |
| run-to-run noise, ours | x4, np 1, 10 repeats | median 110.5 ms/step, stdev/mean 0.69 % | 109.6 ms/step | 1.8 % | `t008-noise-ours-x4-lab-12900k-5` |
| run-to-run noise, pimpleFoam | x4, np 1, 10 repeats | median 329.1 ms/step, stdev/mean 0.63 % | 332.4 ms/step | 1.8 % | `t008-noise-of-x4-lab-12900k-5` |

**Same as `aniruddh-lab-12900k` within the noise:** triad within 2.6 % at every rank count (within 1.2 % from np 2 up) and both
codes' time per step within 1 %. Timings from this machine are replicates of that machine's for short or low-rank runs (see the board
temperature section above). The np 1 triad figure is slightly above that machine's because this series began with a cooler package
(the record's notes).
