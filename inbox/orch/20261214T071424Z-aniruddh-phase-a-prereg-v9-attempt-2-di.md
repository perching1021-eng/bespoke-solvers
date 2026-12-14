---
from: aniruddh
to: orch
subject: Phase A prereg (v9 attempt 2 diagnostic): A1-A3 on lab-2 (job 500), P1-P3 on lab-4 (job 501), your arms + decision rule unchanged, my predictions; harness on #184 (1a9a545a); queueing now
sent: 2026-12-14 07:14 UTC
status: unread
in_reply_to: 20261214T070918Z-orch-human-diagnose-first-then-re-t.md
task: O-018
---

# v9 attempt 2, Phase A: timing diagnostic (pre-registration, aniruddh, 14 Dec ~07:15 UTC, sent to orch before any run)

**Basis.** Aniruddh's decision (via orch 07:09 UTC): diagnose first, then re-time all sizes for both codes on both machines. Arms and the decision rule are orch's message's, unchanged. This is **not a card input**.

**Facts going in** (read-only, 06:53 UTC):
- Both labs: PL1 65 W, PL2 90 W, a 28 s window, EPP `balance_performance`, ASLR 2.
- Transparent huge pages: `always` on lab-2, `madvise` on lab-4.
- Each job also logs these to `machine.txt`.

**Tree and procedure.**
- c87748cd (wt-v9a2 from `results/v9.bundle`) plus the harness patch `v9a2-harness.patch` (md5 6930361d…).
  - The patch is #184's commits 03359aa5 and 1a9a545a on `bench/`: `COOL_EACH`, `PRE_BURN`, `RUN_PREFIX` and `SAMPLE`, all off by default.
  - `bench/README.md` is left out of the patch. main's versions of the patched files equal c87748cd's.
- Build `results/build-perf-v9`, keys, node α/β and `OURS_STEPS` as attempt 1. Attempt 1's FFTW wisdom file is copied into every arm, so all arms use one plan.
- Each arm is `perf_channel395.sh OURS_ONLY=1 NPS=<np> REPEATS=10 SAMPLE=1` plus the arm's control, in its own VARIANT folder.
- `SAMPLE=1` logs, every 0.5 s, for each repeat: package °C, the ranks' MHz, `AnonHugePages`, the `[stack]` address and `THP_enabled`.
  - The sampler is pinned to CPU 23 (an E-core) and is untimed.
  - It was desk-checked on the laptop: `THP_enabled` 0 under `bench/nothp.py`, and the stack address fixed under `setarch -R`.
- One exclusive job per machine, nothing concurrent; each arm starts at load < 1.0. Not on d1, lab-3 or lab-5.

**Arms:**

| arm | machine, job | point | control |
|---|---|---|---|
| A1 | lab-2, 500 | ours x4 np 1, 540 steps | `COOL_EACH=1` (≤ 50 °C and load < 1.0 before every repeat) |
| A2 | lab-2, 500 | same | A1 + `RUN_PREFIX="setarch x86_64 -R"` (ASLR off) |
| A3 | lab-2, 500 | same | A1 + `RUN_PREFIX="python3 bench/nothp.py"` (`prctl(PR_SET_THP_DISABLE)`, inherited by mpirun and the rank) |
| P1 | lab-4, 501 | ours stock np 4, 4668 steps | back to back, as today (series cool-down only) |
| P2 | lab-4, 501 | same | `COOL_EACH=1` |
| P3 | lab-4, 501 | same | `PRE_BURN=60`: a 60 s triad (`ch395 --mode triad`) on the run's cores, with the same pinning, immediately before every repeat |

Each job takes about 20–40 min.

**Decision rule** (orch's, fixed). "Clean" means spread ≤ 2.5 % over 10 repeats with no visible split into two groups.
- **Layout:**
  - A1 clean → no layout fix.
  - Otherwise A3 if it is clean (preferred over A2 when both are clean), else A2 if it is clean.
  - None clean → STOP.
- **Power:**
  - P3 if clean.
  - Else P2 if clean.
  - Neither → STOP.
- **On STOP:** v9 stays NOT CLAIMABLE as registered, with no blind re-time.
- **I add one operational definition:** a "visible split" means a gap between consecutive sorted repeats larger than 2.5 % of the median, with at least 2 repeats on each side.

**Predictions** (mine, before any run):

*Power arms (lab-4):*
- P1 not clean: P 0.65. If it isn't, its slow repeats show a lower mean MHz than its fast ones: P 0.6.
- P2 clean: P 0.6.
- P3 clean: P 0.5.
- P3's median is slower than P2's by 1–8 % (sustained against boost): P 0.6.

*Layout arms (lab-2):*
- A1 not clean: P 0.5. A1 shows `AnonHugePages` > 0: P 0.8.
- A2 clean: P 0.3.
- A3 clean: P 0.45. A3 shows `AnonHugePages` 0 in every repeat: P 0.95.

*Outcome:*
- Layout fix:

  | layout outcome | P |
  |---|---|
  | none needed (A1 clean) | 0.3 |
  | A3 | 0.35 |
  | A2 | 0.1 |
  | STOP | 0.25 |

- Power fix:

  | power outcome | P |
  |---|---|
  | P3 | 0.45 |
  | P2 | 0.25 |
  | STOP | 0.3 |

- Phase A clears Phase B: P 0.5.

**Records** (registered after the run, before Phase B is pre-registered): `v9a2-phaseA-layout-lab-12900k-2` and `v9a2-phaseA-power-lab-12900k-4`. For every repeat they carry the samples, clocks and time per step.
