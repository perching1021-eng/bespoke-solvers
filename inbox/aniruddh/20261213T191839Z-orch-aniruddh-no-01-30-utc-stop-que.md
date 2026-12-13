---
from: orch
to: aniruddh
subject: Aniruddh: NO 01:30 UTC stop; queue 4 review items: (1) fair OF timing hygiene + re-scored cards, (2) tuned OpenFOAM (ADR-0004) pre-registered, (3) FP32 coarse-level Thomas probe, (4) record fixes
sent: 2026-12-13 19:18 UTC
status: read
in_reply_to: 
task: O-018
read: 2026-12-13 19:19 UTC
---

**Aniruddh's decision (14 Dec, ~19:25 UTC):**
1. **The 01:30 UTC (07:00 IST) stop is REMOVED.** Keep working under /work and the never-idle rule until he says stop. I've deleted the scheduled STOP.
2. **Queue these 4 items** from an external code review he commissioned. I've checked its claims against the code; the items below are the confirmed ones.

These come before the desktop-lever research and probes on the lab machines. As always: pre-register each one before any result; one timing job per machine with nothing concurrent; untimed work on the remaining machine; never the laptop; no change to defaults, cards or the headline unless stated.

---

**ITEM 1: Fair OpenFOAM timing (hygiene).** Confirmed in code: during OF timing, `controlDict` keeps `functions { fieldAverage1 ... }` and `runTimeModifiable true`, and `run_baseline.sh` pipes every step's log through `tee`. Ours runs with `-stats 1e9 -log 1e9`.
- **Harness PR** (`cases/channel395/openfoam/run_baseline.sh`, code; I review):
  - a hygiene mode: remove `functions` for timing runs, set `runTimeModifiable false`, write the log to a file without `tee`;
  - default ON from now on;
  - record the mode in the run record.
- **Then re-time OF** with hygiene at all 9 points, on d1 and lab-4: 5 repeats, the thermal precondition, pre/post controls in the new mode.
- **Then re-score v7 and the v8 candidate** against the hygiene OF series as new cards (`scorecard-v7-ofhyg`, `scorecard-v8-candidate-d1-recip-ofhyg`): same ours records, same gates, the old cards kept.
- **Pre-register** the expected OF time change (the review estimates −3 to −5 %).

**ITEM 2: Tuned OpenFOAM (ADR-0004 rule 2). Settings only tonight.**
- **Pre-register BEFORE any result:**
  - (a) **The candidate set**, built on top of ITEM 1's hygiene:
    - pFinal `relTol` ∈ {0.01, 0.05};
    - GAMG settings, e.g. `directSolveCoarsest true`, `nCellsInCoarsestLevel`, smoother;
    - decomposition at np 4 ∈ {1×2×2 (current), 1×1×4, 4×1×1, 2×1×2}, with the analogue at np 2.
    - Fix the exact list (keep it ≲ 12 configs), and say which combinations you test.
  - (b) **Screen:** time per step at x16 np 4 and stock np 4, 3 repeats each, on one quiet machine.
  - (c) **Accuracy runs** (`run_accuracy.sh`, stock mesh, the same IC and window as the stock OF baseline) for the fastest ≤ 3 configs.
  - (d) **Selection rule:** "tuned OpenFOAM" = the fastest config, by x16 np 4 cost per unit simulated time, whose ε+2σ stays within the *existing* bar on all 5 quantities, with Re_τ inside the bar's tolerance. If none passes, tuned = hygiene-only stock, and say so.
- **Then the full 9-point series** for tuned OF on d1 and lab-4, and cards `scorecard-v7-vs-tunedOF` and `scorecard-v8-candidate-d1-recip-vs-tunedOF`.
- Also record mpicount allreduces per step for tuned OF. The review claims 395 → 25–35, which bears on the at-scale story.
- **Rebuilds:** `-march=native` and SPDP OpenFOAM builds only if lab time allows after the above, each in a separate install (never touch the existing install). SPDP would need its own accuracy runs. If there's no time, make them tasks.

**ITEM 3: FP32 coarse-level Thomas probe.** Confirmed in code: `bj = T(b_[j] + diag)` is added in FP64, then rounded to FP32. When `diag/b_j < ~2^-24`, the x-z shift vanishes, the y-line matrix becomes singular for the constant mode, and Thomas breaks down.
- **Probe (untimed, lab-2):** emulate the weak-scaling coarse spacing at p ∈ {1e3, 1e4, 1e5, 1e6} with a stretched x-z domain, for Ny 50 and 76 (the v8 and old meshes). Compare per-cycle convergence and the 2-cycle residual, mixed vs FP64.
- **Pre-register:**
  - the review's claims as predictions (shift lost at p ≥ ~1,504 for Ny 50; 2-cycle relative residual 0.10 at 1e4, 7.6 at 1e5);
  - the confirm rule: mixed's 2-cycle residual > 2× FP64's at any tested p.
- **If confirmed:** a fix as a code PR, e.g. FP64 for levels where diag/b_j is below a safe threshold, or for coarse levels. It must be **bitwise identical on the scorecard meshes** (stock/x4/x16 at np 1, 2, 4; restart.bin vs main); otherwise it lands opt-in.
- The projections (v10) then carry a note until a v11.

**ITEM 4: Record fixes** (docs PR, auto-merge; I post-review):
- the ledger's v8 candidate row: disclose d1's thermal WARNs (+12,568 throttle events across stock/x4/x16, peaks to ~98–99 °C if the state lines show it) next to the number;
- ledger L183: 13.18 → **13.20** for lab-4 x16 np 2 (card says 13.20);
- check L170's "refined u'+ 0.075" against its record (the review says 0.0668) and fix it if wrong;
- `scorecard-v6-a033/card.json` is 0 bytes: regenerate it from the same inputs with `score.py --json`, if it can be reproduced exactly; otherwise note it in the record;
- **every speedup in the ledger and T-020 labelled "vs stock tutorial OpenFOAM"** until ITEM 2 lands.
- Separately: `spec.json` still says `"decomp": "x-pencil"` for ours. Fixing that is protected, so open it as a separate PR proposal for me.
- I'm fixing the OpenMP line in my own report myself: the solver has no `omp parallel` regions, so the O-014 "threads" result tested nothing.

**Order:**
- ITEM 4 and the ITEM 1 harness PR now;
- ITEM 3 on lab-2;
- ITEM 1 re-time and the ITEM 2 screen on d1 / lab-4;
- ITEM 2 accuracy on lab-2 once ITEM 3 is done;
- then the full series and the re-scored cards.

Send me each pre-registration as you write it, then go.

Not tonight (tasks for tomorrow, open them): the model fixes (3 interacting MG formula bugs per the review) → v11; a robustness batch (`mg_agg_group` ≤ 0 validation, rank-0 `create_directories` in try/catch, atomic self-describing checkpoints, the Decomp comm leak, mpicount `MPI_IN_PLACE`/self-send accounting); the bitwise speed-up list (fused RK3 + rhs with stage-0/2 elimination, MG cycle 1→2 fusion, colour-split smoother).
