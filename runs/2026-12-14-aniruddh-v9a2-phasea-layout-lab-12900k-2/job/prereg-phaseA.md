# v9 attempt 2, Phase A: timing diagnostic (pre-registration, aniruddh, 14 Dec ~07:15 UTC, sent to orch before any run)

**Basis.** Aniruddh's decision (via orch 07:09 UTC): diagnose first, then re-time all sizes for both codes on both machines. Arms and the decision rule are orch's message's, unchanged. This is **not a card input**.

**Facts going in** (read-only; corrected 07:17 UTC):
- Both labs: PL1 65 W, PL2 90 W, a 28 s window, EPP `balance_performance`, ASLR 2.
- Transparent huge pages: **`madvise` on both labs**.
- **Correction.** At 06:53 I reported lab-2 as `always`. That line was the laptop's own setting, printed by the same command. Each job's `machine.txt` at 07:15 shows `madvise` on lab-2 and on lab-4.
- Our solver never calls `madvise(MADV_HUGEPAGE)` (`grep` of `solvers/channel395/src`), so it most likely gets no huge pages on either lab.
- **First queueing.** Jobs 500 and 501 were first queued at 07:14 UTC. Both stopped at a path check at 07:15, before any run: no FFTW wisdom file exists with `poisson.solver=mg`. Nothing was timed. The jobs were re-queued without that step.
- **Third queueing (07:18) ran only the first arm on each machine** (A1 in job 500, P1 in job 501): the arm loop read its list on stdin, and mpirun consumed it. Both arms are complete as pre-registered and are kept. The other arms run as jobs 502 (A2, A3) and 503 (P2, P3), queued 07:24 UTC with the loop reading fd 3, on the same tree, machine and procedure.
- **Second queueing (07:16).** It stopped again before any timed run, at the harness's cmake step: a fresh worktree did not match the build dir's cache. Phase A now runs in wt-v9 (third queueing, about 07:19).

**Tree and procedure.**
- c87748cd in **wt-v9**, attempt 1's own worktree, so the build (`results/build-perf-v9`) is attempt 1's and the harness's cmake step is a no-op. The patch is applied for the job and removed after it. Plus the harness patch `v9a2-harness.patch` (md5 6930361d…).
  - The patch is #184's commits 03359aa5 and 1a9a545a on `bench/`: `COOL_EACH`, `PRE_BURN`, `RUN_PREFIX` and `SAMPLE`, all off by default.
  - `bench/README.md` is left out of the patch. main's versions of the patched files equal c87748cd's.
- Build `results/build-perf-v9`, keys, node α/β and `OURS_STEPS` as attempt 1. Each arm's untimed 6-step pre-run is the harness's, as in attempt 1. No wisdom file is written with the multigrid solver.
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
| A3 | lab-2, 500 | same | A1 + `RUN_PREFIX="python3 bench/nothp.py"` (`prctl(PR_SET_THP_DISABLE)`, inherited by mpirun and the rank). With THP `madvise` this is probably a no-op, so it also serves as a replicate of A1 |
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

**AMENDMENT to the layout rule (orch, msg `20261214T073050Z`, sent 07:30:50 UTC; logged here 07:37 UTC).**
- **Reason.** Both labs are `madvise`, and A1 shows `AnonHugePages` 0, so A3 cannot be a fix. The preference for A3 rested on my wrong THP fact.
- **A3 counts only as a replicate of A1** (same procedure; kept in the queue unchanged). A1 and A3 are pooled to 20 repeats and reported as evidence of how often the single slow outlier occurs. A3 is never chosen as a fix.
- **Layout:** A2 clean → A2 (ASLR off) is the layout fix, applied to both codes on both machines in Phase B. A2 not clean → STOP.
- **Power rule unchanged.**
- **Timeline, stated exactly.**
  - A2's last repeat ended on lab-2 at 07:28:42 UTC. A3 was running when orch sent the amendment (it ended 07:34:13).
  - Nobody had read an A2 or A3 result when the amendment was sent.
  - I read A2's, A3's and P2's results at 07:35 UTC, *before* reading orch's message at 07:36 UTC.
  - So the amendment predates any reading of the results, but my change to `analyse_phaseA.py` (07:37 UTC) came after I had read them. The change implements orch's text verbatim.
  - The superseded rule is kept in the script's docstring.
- **On STOP:** v9 stays NOT CLAIMABLE as registered, with no blind re-time.
- **I add one operational definition:** a "visible split" means a gap between consecutive sorted repeats larger than 2.5 % of the median, with at least 2 repeats on each side.

**Predictions** (mine, before any run):

*Power arms (lab-4):*
- P1 not clean: P 0.65. If it isn't, its slow repeats show a lower mean MHz than its fast ones: P 0.6.
- P2 clean: P 0.6.
- P3 clean: P 0.5.
- P3's median is slower than P2's by 1–8 % (sustained against boost): P 0.6.

*Layout arms (lab-2)* (revised for THP `madvise` before any run; the first draft's THP predictions are withdrawn):
- A1 not clean: P 0.5. A1 shows `AnonHugePages` 0 in every repeat: P 0.9.
- A2 clean: P 0.3.
- A3 gives the same clean or not-clean verdict as A1: P 0.85. A3 shows `AnonHugePages` 0 in every repeat: P 0.95.

*Outcome:*
- Layout fix:

  | layout outcome | P |
  |---|---|
  | none needed (A1 clean) | 0.35 |
  | A3 | 0.05 |
  | A2 | 0.2 |
  | STOP | 0.4 |

- Power fix:

  | power outcome | P |
  |---|---|
  | P3 | 0.45 |
  | P2 | 0.25 |
  | STOP | 0.3 |

- Phase A clears Phase B: P 0.4.

**Records** (registered after the run, before Phase B is pre-registered): `v9a2-phaseA-layout-lab-12900k-2` and `v9a2-phaseA-power-lab-12900k-4`. For every repeat they carry the samples, clocks and time per step.
