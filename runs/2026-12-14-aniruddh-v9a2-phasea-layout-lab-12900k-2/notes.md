# v9 attempt 2, Phase A: layout arms on `aniruddh-lab-12900k-2` (jobs 500 and 502)

**Question.** In attempt 1, lab-2's ours x4 np 1 point failed the 5 % spread gate at 5.5 %: one repeat was slow at an unchanged clock. Is that slow repeat a memory-layout effect, and can a procedural fix that applies identically to both codes remove it?

This is a **diagnostic, not a card input.**
- Basis: Aniruddh's decision (~07:05 UTC 14 Dec, via orch's message `20261214T070918Z`): diagnose first, then re-time.
- Pre-registration: `job/prereg-phaseA.md`, sent to orch at 07:14 UTC before any arm ran, with corrections at 07:16 and 07:23 UTC.
- Rule amendment: orch, 07:30:50 UTC (see below).

**Setup.**
- Tree: attempt 1's build (`wt-v9` at c87748cd) plus the harness patch of PR #184 (`v9a2-harness.patch`, md5 6930361d…; bench/ only; restored afterwards).
- Run: ours x4 (60×50×48 mesh), np 1, 540 steps, 10 repeats per arm. Keys, node α/β and OURS_STEPS are the same as attempt 1's card.
- Every arm cools down before each repeat (`COOL_EACH=1`: package ≤ 50 °C, then 1-min load < 1.0).
- Every arm runs the sampler (`SAMPLE=1`, `bench/sample_run.sh`). Every 0.5 s it logs per rank: MHz, package °C, `AnonHugePages`, the [stack] address (the ASLR probe) and `THP_enabled`.

**Arms.**
- **A1**, baseline: no prefix.
- **A2**, ASLR off: `RUN_PREFIX="setarch x86_64 -R"`. The personality is inherited by mpirun's ranks, as the fixed [stack] address 7ffffffdc000 in every repeat shows.
- **A3**, THP off for the process: `RUN_PREFIX="python3 bench/nothp.py"` (prctl PR_SET_THP_DISABLE). The rank shows `THP_enabled 0`.

**Machine.** THP is `madvise` (as on lab-4), ASLR 2, EPP balance_performance, RAPL PL1 65 W / PL2 90 W, window 28 s (`machine.txt`).

**Decision rule** (orch's, as amended 07:30:50 UTC). "Clean" means spread ≤ 2.5 % over 10 repeats with no split. A split is a gap > 2.5 % of the median between consecutive sorted repeats, with at least 2 repeats on each side.
- A2 clean → A2 (ASLR off) is the layout fix. Otherwise STOP.
- A3 is a replicate of A1 only, never a fix. A1 and A3 are pooled to 20 repeats.

The original rule preferred A3 when both A2 and A3 were clean. That preference rested on my wrong report that lab-2's THP was `always`; it is `madvise`. The amendment was sent before anyone had read an A2 or A3 result. I read A2's and A3's results at 07:35 UTC and orch's amendment at 07:36. I changed `analyse_phaseA.py` at 07:37, implementing orch's text verbatim; the docstring keeps the superseded rule. Full timeline: `job/prereg-phaseA.md`.

**Results.** Median time per step, ms. Full per-repeat table: `job/verdict.txt`.

| arm | median ms | spread % (time/step) | spread % (wall, the gate's) | split | clean | stack | AnonHugePages |
|---|---|---|---|---|---|---|---|
| A1 baseline | 49.273 | 5.16 | 5.16 | no | **no** | random | 0 in every repeat |
| A2 ASLR off | 49.170 | 0.34 | 0.31 | no | **yes** | fixed | 0 |
| A3 THP off | 49.286 | 0.54 | 0.54 | no | yes (replicate only) | random | 0 |

- **A1:** 9 repeats at 49.19–49.38 ms. r3 ran at 51.734 ms (+5.0 %) at the same mean clock (5088 MHz against 5032–5091 MHz for the others), with no huge pages and a normal package temperature.
- **A1 + A3 pooled** (20 repeats, ASLR on): median 49.282 ms. One repeat was more than 2.5 % above the median (A1 r3); pooled spread 5.21 %.
- **A2:** 0 slow repeats out of 10.

**Verdict.** Under the amended rule, the layout fix is **A2 (ASLR off, `setarch x86_64 -R`)**. Phase B applies it to both codes on both machines.

**Caveats.**
- The evidence that ASLR *causes* the outlier is weak. ASLR-on gave 1 slow repeat in 20; ASLR-off gave 0 in 10. If the rate were 1 in 20, 0 in 10 would happen by chance with probability ≈ 0.6.
- What A2 does establish is the rule's question: under ASLR off, 10 repeats were tight (0.31 %). A2's median is also the lowest of the three, by 0.2 %.
- The A3 THP-off arm can't have changed memory behaviour: `AnonHugePages` was already 0 under `madvise`. That it was clean only shows how rare the outlier is.

**Predictions** (from the prereg).
- A1 not clean, P 0.5: happened.
- A1 `AnonHugePages` 0 in every repeat, P 0.9: happened.
- A2 clean, P 0.3: happened.
- A3 same verdict as A1, P 0.85: **missed**. A3 was clean and A1 was not.
- A3 `AnonHugePages` 0, P 0.95: happened.
- Layout outcome A2, P 0.2: happened, under the amended rule. Under the original rule the outcome would have been A3 (P 0.05).

**Queueing history** (all in `joblog.txt`).
1. Job 500's first try stopped at a missing-wisdom path check before any run (07:15).
2. Its second try ran in a fresh worktree, where cmake refused the build directory's cache. All three arms failed at once, before any timed run (07:16).
3. Its third try ran A1 only (07:18–07:23). mpirun read the loop's here-string from stdin, which ended the arm loop.
4. A2 and A3 then ran as job 502 (07:24–07:34). The loop now reads from fd 3, and runs take stdin from /dev/null.

No arm was re-run or dropped after its result was seen.

**Files.**
- `perf-…-v9a2A{1,2,3}/`: run_scaling records, per-repeat `samples.txt` and `clocks.txt`, `restart.txt`.
- `A{1,2,3}.txt`: harness output.
- `machine.txt`, `commit.txt`, `v9a2-harness.patch`.
- `job/`: prereg, analysis script, verdict, job scripts and include.
- Not copied: restart.bin.
