# Machine: aniruddh-lab-12900k-3

One of four further lab desktops that Aniruddh gave the agent ssh access to on 2026-12-12 (13:20 UTC), the same model as
[`aniruddh-lab-12900k`](aniruddh-lab-12900k.md). Everything in that file applies here unless this one says otherwise: CPU, cores and
pinning recipe, board and sensors, governor, thermald-managed power limit and its consequences for timed runs. The network address and
hostname are kept out of git; records name the machine by this id.

| Item | Value (read on the machine, no root, 2026-12-12) |
|---|---|
| owner / agent | aniruddh |
| CPU model | Intel Core i9-12900K, 8 P-cores with HT + 8 E-cores = 16 cores / 24 threads (P-core CPU ids 0–15, E-cores 16–23) |
| RAM | 61 GiB visible (`free -g`), same as `aniruddh-lab-12900k`. The board's sensors (`gigabyte_wmi`, coretemp, nvme) match; the DIMM layout is not readable without root, so it is checked by the triad record below |
| OS | Ubuntu 26.04 LTS |
| system tools | **no compiler, no git, no pip**: runs prebuilt binaries only (OpenFOAM, and our solver built on an identical machine with `-march=native`) |
| network | 1 GbE (`/sys/class/net/*/speed` = 1000) |
| governor, power | `powersave`; thermald active (as on `aniruddh-lab-12900k`) |
| MPI, FFTW, Python venv, OpenFOAM v2606 | **copied from `aniruddh-lab-12900k`** (same user and absolute paths under `results/`, same CPU, so the `-march=native` builds run unchanged): OpenMPI 5.0.11, FFTW 3.3.11, Python venv with cmake 4.5.1 and numpy 2.5.5, OpenFOAM v2606 (its build intermediates left out). Checked: `pimpleFoam` and `mpirun` run, numpy imports |

## Queue
The same job queue and thermal monitor as `aniruddh-lab-12900k` (`results/queue/runner.sh`, `monitor.sh`, `clocks.sh`; slots P, E, A, X;
board-sensor STOP rule). Timed jobs use slot X: the whole machine idle.

## Board temperature: excluded from loaded runs
Under one 8-rank OpenFOAM run (package 80 °C) the board sensor `gigabyte_wmi` temp5 reached 107 °C within 10 minutes, past the queue's
105 °C STOP rule; the same load gives 96–98 °C on `aniruddh-lab-12900k` and -2. The run was killed and the queue stopped (log
`FAILED (machine)`, 2026-12-12 13:36 UTC; `ESCALATE:` for a human to check its airflow and fans). -5 later showed the same (its file).

## Measured ceilings
**Not measured.** The T-008 checks were not run, because the machine is excluded from loaded runs (above). Nothing timed on this machine
is used until a human has checked its cooling and the T-008 checks agree with `aniruddh-lab-12900k`'s records.
