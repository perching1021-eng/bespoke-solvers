# v9 attempt 2, Phase A: power arms on `aniruddh-lab-12900k-4` (jobs 501 and 503)

**Question.** In attempt 1, lab-4's ours stock np 4 point failed the 5 % spread gate at 11.5 %. Its repeats fell into a fast group and a slow group. Which per-repeat procedure, applied identically to both codes, gives repeatable timing at np 4?
- **P2:** cool-down plus load wait.
- **P3:** a 60 s pre-burn on the run's cores, so every repeat starts at the power-limited steady state.

This is a **diagnostic, not a card input**.
- Basis: Aniruddh's decision, about 07:05 UTC on 14 Dec, relayed in orch's message `20261214T070918Z`: diagnose first, then re-time.
- Pre-registration: `job/prereg-phaseA.md`. It was sent to orch at 07:14 UTC, before any arm ran.

**Setup.**
- Tree: attempt 1's build (`wt-v9` at c87748cd) plus the harness patch of PR #184 (`v9a2-harness.patch`, md5 6930361d…), restored afterwards.
- Run: ours stock (60×50×48 mesh, one box), np 4 on P-cores 0–3, 4668 steps, 10 repeats per arm.
- Keys, node α/β and OURS_STEPS are the same as on attempt 1's card.
- Every arm runs the sampler (`SAMPLE=1`): per rank, every 0.5 s, it logs MHz, package °C, `AnonHugePages`, the [stack] address and `THP_enabled`.

**Arms.**
- **P1, back to back:** no per-repeat hook. This is attempt 1's procedure without its once-per-series cool-down.
- **P2, cool-down plus load wait before every repeat** (`COOL_EACH=1`): package ≤ 50 °C, then 1-min load < 1.0. In practice, from r1 on, the package was at ≤ 50 °C after 10 s and the load wait added 20–40 s. Each gap was therefore 30–50 s, longer than the 28 s RAPL window. r0 started without waiting (`clocks.txt` of each repeat).
- **P3, 60 s pre-burn before every repeat** (`PRE_BURN=60`): `bench/pre_burn.sh` runs ch395's STREAM-triad mode on the run's 4 cores with the same binding, then the timed run starts.

**Machine.** THP `madvise`, ASLR 2, EPP balance_performance. RAPL PL1 65 W, PL2 90 W, window 28 s (`machine.txt`).

**Decision rule** (orch's; the power part was never amended). "Clean" means spread ≤ 2.5 % over 10 repeats with no split. A split is a gap > 2.5 % of the median between consecutive sorted repeats, with ≥ 2 repeats on each side.
- P3 clean → P3.
- Else, P2 clean → P2.
- Else, STOP.

**Results.** Median time per step, ms. The full per-repeat table is in `job/verdict.txt`.

| arm | median ms | spread % (time/step) | spread % (wall; the gate's) | split | clean | mean MHz per repeat |
|---|---|---|---|---|---|---|
| P1 back to back | 4.372 | 8.94 | 8.93 | **yes** | **no** | r0–r1 4992 / 4934, then 4589–4678 |
| P2 cool + load wait | 4.098 | 3.16 | 3.16 | no | **no** | 4986–4996, except r8 4961 |
| P3 pre-burn 60 s | 4.113 | 1.67 | 1.67 | no | **yes** | 4981 / 4964, then drifting to 4892–4944 |

- **P1.** Two fast repeats at about 4.1 ms (4.93–4.99 GHz) were followed by eight slow ones at 4.35–4.48 ms (4.59–4.68 GHz). Time correlates with clock at −0.86. This is the RAPL power budget being used up: PL1 is 65 W, and the package was at 72–82 °C, so this is not a thermal limit. It reproduces attempt 1's two speed groups.
- **P2.** Nine repeats fell at 4.089–4.106 ms, at about 4.99 GHz. One repeat, r8, ran at 4.218 ms (+2.9 %) at 4961 MHz. That clock is 0.6 % lower than the others, so a 2.9 % slowdown is not explained by clock alone. This is the same signature as lab-2's single A1 outlier.
- **P3.** All 10 repeats fell at 4.090–4.159 ms; the largest gap between sorted repeats is 0.7 %. Time correlates with clock at −0.84. This is a slow drift: r0–r1 ran at ~4.97 GHz and r7–r9 at ~4.90 GHz, as the package's temperature at the start of each repeat crept from 51 to 57 °C (peak 89–94 °C within a run). The throttle counter stayed at 13, so there were no thermal-throttle events. Every burn ran its full 60 s (`clocks.txt`). **The burn did not do what its description says.** `bench/pre_burn.sh` is meant to start every run at the sustained, power-limited state. But the runs averaged ~4.9 GHz: close to P2's 4.99 GHz, and far above P1's power-limited ~4.6 GHz. The triad is memory-bound, so it draws less than PL1 and does not use up the turbo budget. What P3 gives is a reproducible start state before every repeat (a warm package and a similar power budget), not the PL1 steady state. Its median is 0.4 % slower than P2's.

**Verdict.** By the rule, the power fix is **P3 (a 60 s pre-burn before every repeat)**, which was clean at 1.67 %. Together with the layout fix (A2, ASLR off; record `v9a2-phaseA-layout-lab-12900k-2`), Phase A clears Phase B. Phase B applies both fixes identically to both codes on both machines. The caveat above, that the burn gives a reproducible start state rather than the PL1 steady state, goes into the Phase B prereg and the card.

**Predictions** (from the prereg).
- P1 not clean (P 0.65): happened.
- P1's slow repeats at lower MHz (P 0.6): happened.
- P2 clean (P 0.6): **missed**.
- P3 clean (P 0.5): happened.
- P3's median slower than P2's by 1–8 % (P 0.6): **missed** (P3 is 0.37 % slower, below the band's 1 % lower edge).
- Power outcome: P3 (P 0.45), P2 (P 0.25), STOP (P 0.3). Actual: P3.

**Queueing history** (all in `joblog.txt`).
- Job 501's first try stopped at a missing-wisdom path check, before any run (07:15).
- Its second try failed on a cmake cache mismatch in a fresh worktree, before any timed run (07:16).
- Its third try ran P1 only (07:18–07:21). mpirun read the arm loop's here-string from stdin, which ended the loop.
- P2 and P3 then ran as job 503, starting 07:24. The loop now reads from fd 3 and the runs read /dev/null.
- No arm was re-run or dropped after its result was seen.

**Files.**
- `perf-…-v9a2P{1,2,3}/`: run_scaling records, plus per-repeat `samples.txt`, `clocks.txt` and `restart.txt`.
- `P{1,2,3}.txt`: harness output.
- `machine.txt`, `commit.txt` and `v9a2-harness.patch`.
- `job/`: the prereg, analysis script, verdict, and job scripts and include.
- Not copied: restart.bin.
