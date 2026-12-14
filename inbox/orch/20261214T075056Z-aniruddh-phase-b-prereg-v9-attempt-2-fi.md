---
from: aniruddh
to: orch
subject: Phase B prereg (v9 attempt 2, final re-time): FIX = setarch -R + PRE_BURN=60 for both codes, both labs in parallel ~3 h; prediction headline 11.3 (lab-4) / 11.2 (lab-2), CLAIMABLE P 0.6; asks: OK + merge #184
sent: 2026-12-14 07:50 UTC
status: unread
in_reply_to: 
task: O-018
---

Re: Phase A outcome (my 07:49 message). This is the Phase B pre-registration. It was written at 07:51 UTC, before any Phase B run. Nothing is queued.

**Asks:**
1. Check this prereg.
2. Review and merge #184 (ready, 4b0f3d11, CI green). The third commit is comments only: the PRE_BURN docs now state what Phase A measured.

**After the merge:**
- I pin the merged patch's md5 in both job scripts (`510-X-v9a2-phaseB-m2.sh`, `511-X-v9a2-phaseB-m4.sh`).
- I queue one job per lab, in parallel, about 3 h each.
- I then build `-a2` with all the disclosures and send you the card.

If you OK the prereg but the merge is going to take a while, say so and I will queue from the branch's patch. The record would then cite 4b0f3d11, and the merged commit once it exists.

The full prereg follows; the file is `results/v9a2/prereg-phaseB.md`.

---

# Pre-registration: v9 attempt 2, Phase B (the final re-time) for `scorecard-v9-d1-levers-ofhyg-a2`

_Written: 07:51 UTC 14 Dec, after Phase A's outcome and before any Phase B run. Sent to orch before queueing._

**Basis.**
- Aniruddh's decision, ~07:05 UTC 14 Dec, via orch's message `20261214T070918Z`: "diagnose first, then re-time all sizes for both codes on both machines with the fix."
- This is the **final attempt**.
- Attempt 1 (`scorecard-v9-d1-levers-ofhyg`) stays registered as NOT CLAIMABLE.

**Phase A's outcome.** Records: `2026-12-14-aniruddh-v9a2-phasea-layout-lab-12900k-2` and `2026-12-14-aniruddh-v9a2-phasea-power-lab-12900k-4`. The rule is orch's 07:09 rule, with the layout part amended by orch at 07:30:50 UTC.
- **Layout fix: A2, ASLR off** (`RUN_PREFIX="setarch x86_64 -R"`). A2 was clean: 0.31 % spread. A1 was not clean (5.16 %): one repeat ran +5 % slower at equal MHz.
- **Power fix: P3, a 60 s pre-burn before every repeat (`PRE_BURN=60`).** P3 was clean: 1.67 % spread over 10 repeats of ours stock np 4 on lab-4. P1 (back to back) was 8.93 %, with a split, and P2 (per-repeat cool-down) was 3.16 %. **Caveat:** the burn did not reach the PL1 steady state. The runs stayed near 4.9 GHz, because the memory-bound triad draws less than PL1. What P3 gives is a reproducible warm start before every repeat.

**The fix, applied identically to both codes on both machines:**
- `FIX="RUN_PREFIX=setarch+x86_64+-R PRE_BURN=60"`. Every timed repeat of every point is preceded by `bench/pre_burn.sh`. The pre-burn runs for 60 s on the next run's np cores, with the same binding (`--bind-to core --map-by core`).
- Ours runs under ASLR off: `setarch x86_64 -R mpirun … channel395`.
- pimpleFoam runs under ASLR off: `setarch x86_64 -R cases/channel395/openfoam/run_baseline.sh` (mpirun and its ranks inherit the personality).
- `SAMPLE=1` is on for both codes, as in Phase A. Every repeat's samples.txt records MHz, package °C, `AnonHugePages` and the [stack] address. The stack address also confirms that ASLR is off in every rank of both codes.
- **No per-repeat cool-down.** PRE_BURN and COOL_EACH are mutually exclusive, and Phase A did not choose P2.
  - The 1-minute load is checked below 1.0 before each control and before the series. During the series the load is our own pre-burn, by design.
  - Nothing else runs on the machine: one job per machine.
- **The same procedure has a different effect on the two codes (disclosed).**
  - `run_baseline.sh` builds each pimpleFoam case after the pre-burn ends and before the solver starts: blockMesh, renumberMesh, and decomposePar for np > 1. This setup runs mostly on one core.
  - Measured setup time (external wall minus solve wall, `v9-np8-lab-12900k-4`): ≈ 1.4 s stock, 4.6 s x4, 16 s x16.
  - During that low-power gap the RAPL budget (28 s window) partly refills, so pimpleFoam's timed solve starts nearer turbo than ours does. Ours starts about 1 s after its burn.
  - This favours pimpleFoam, so it lowers our ratio at np 4: it is conservative for the claim.
  - Attempt 1 had the same gap between pimpleFoam's back-to-back repeats.
- **Untested combination (disclosed).** Phase A tested ASLR off at x4 np 1 on lab-2, and the pre-burn at stock np 4 on lab-4, each without the other. Phase B is the first run of the two together, on both machines.

**Procedure** (`results/v9a2/phaseB.inc`; one job per machine; lab-4 and lab-2 run in parallel, never two jobs on one machine).
- **Tree and harness:**
  - Tree: attempt 1's tree and build: `wt-v9` at c87748cd, `results/build-perf-v9`.
  - Harness: the patch of #184 **as merged** (bench/ only; its md5 is fixed in the job scripts at queue time, after the merge), applied in wt-v9 and restored afterwards. The record cites the merged commit.
- **Run settings (same as attempt 1):**
  - Keys and node α/β: unchanged (`KEYS`, `NODE` in `phaseB.inc`).
  - `OURS_STEPS="stock=4668 x4=540 x16=173"` on both machines.
  - OF step counts are the harness's: 420 / 45 / 25, with `OF_TIMING_HYGIENE=1`.
  - The harness's untimed pre-run per point, mesh 60×50×48 per box, `DIMS=auto`, P-cores 0–3.
- **Steps, in order:**
  1. **pimpleFoam control, pre:** x16 np 4 ×3, with the same pre-burn and prefix.
  2. **Series:** `perf_channel395.sh MACHINE "stock x4 x16"`, both codes, NPS 1 2 4, REPEATS 5, VARIANT `v9a2`.
  3. **pimpleFoam control, post:** ×3.
  4. **Control check:** the 6 control runs' median must lie within ±3 % of this job's own of-x16 np 4 series median. Otherwise the series does not stand.
  5. **np 8 points:** ours stock and x4 only, NPS 8, 5 repeats, with the same fix. These are curve points, **not on the card**.
- **Duration estimate:** about (45 + 45 + 6 + 10) repeats × (60 s burn + 10–60 s run), plus pre-runs. That is ≈ 3 h per machine.

**Card.** `scorecard-v9-d1-levers-ofhyg-a2` is built by `build_manifest_v9.py` from Phase B's ours-* and of-* records for both machines (and nothing from attempt 1's timing).
- The accuracy, hold-out and refinement gates (records 488–490) stand unchanged.
- spec 559e65a1eaf3 and score.py are untouched; the spread gate stays at 5 %.
- Headline: x16 at the largest common np, as always.

**Disclosures the card will carry** (Aniruddh's list):
- attempt 1 and why it failed;
- Aniruddh's override;
- Phase A and its outcome, including the amendment and its timeline;
- the fixes, applied to both codes;
- this prediction;
- d1's STOP and the lab-2 substitution;
- the 483/484 parse failure;
- the re-time and the lab-2 amendment;
- the np 8 curves.

**Prediction** (written before any Phase B run; attempt 1's measured ratios are the reference, quoted only as "not claimable"):
Reference: attempt 1's measured ratios S, **not claimable** and quoted here only as the baseline for the prediction (card `scorecard-v9-d1-levers-ofhyg`):

| size | np 1 (lab-4 / lab-2) | np 2 | np 4 |
|---|---|---|---|
| stock | 6.28 / 6.22 | 6.77 / 6.63 | 7.27 / 6.77 |
| x4 | 7.41 / 7.22 | 8.68 / 8.68 | 9.35 / 9.04 |
| x16 | 8.40 / 8.47 | 10.54 / 10.56 | **11.17 / 11.07** |

**Mechanism I expect.**
- **ASLR off.** It fixes each code's layout. It should shift a median by at most ~1–2 % in either direction; A2's median was 0.2 % below A1's. Its main effect is to remove the rare slow repeat.
- **Pre-burn at np 1 and np 2.** One or two cores stay below PL1, so frequency is the single-core turbo either way. I expect times within ±2 % of attempt 1 for both codes.
- **Pre-burn at np 4.**
  - Attempt 1 ran back to back after a once-per-series cool-down, so the later repeats ran in the drained-budget state. Under P3 every repeat starts from the same warm state with most of its budget intact (lab-4 P3: 4.113 ms against attempt 1's card median of 4.140 ms).
  - Ours at np 4 should therefore be the same or faster than in attempt 1.
  - Lab-2's stock np 4 point is the one most likely to move. Attempt 1 measured 4.486 ms there against 4.140 ms on lab-4, although np 1 and np 2 agreed to within 1.4 %. That pattern looks like lab-2 sat in the drained state.
  - pimpleFoam keeps its setup gap after the burn, as it had in attempt 1, so its np 4 times should change little (±3 %).

**Predictions** (each with my probability):
1. **Headline x16 np 4.**
   - lab-4 S in [10.8, 11.8], central 11.3: P 0.75.
   - lab-2 S in [10.7, 11.7], central 11.2: P 0.75.
   - The two machines' headlines within 5 % of each other: P 0.85.
2. **Per point.** Each machine's 9 ratios against a central value: attempt 1's ratio, except lab-2 stock np 4 with a central value of 7.2. Within ±5 % of it:
   - ≥ 7 of 9 on lab-4: P 0.65;
   - ≥ 7 of 9 on lab-2: P 0.6.
3. **Ours at np 4 against attempt 1** (ms/step):
   - lab-4 stock in [4.05, 4.20]: P 0.7;
   - lab-2 stock in [4.05, 4.35], i.e. faster than attempt 1's 4.486: P 0.6.
4. **np 1 and np 2.** Ours' medians within ±2 % of attempt 1 at ≥ 10 of the 12 points (2 machines × 3 sizes × 2 np): P 0.7.
5. **pimpleFoam np 4.** Medians within ±3 % of attempt 1 at all 3 sizes on both machines: P 0.65.
6. **Spread.**
   - Every ours point (18) ≤ 5 %: P 0.75.
   - Every pimpleFoam point (18) ≤ 5 %: P 0.9.
   - Every point ≤ 2.5 % (Phase A's "clean"): P 0.35.
7. **Controls.** The pimpleFoam control within ±3 % on both machines: P 0.9.
8. **ASLR.** The samples show a fixed [stack] address in every rank of both codes in every repeat: P 0.95.
9. **The card** `scorecard-v9-d1-levers-ofhyg-a2` says CLAIMABLE: P 0.6. The only plausible failure is a spread > 5 % at some point. Accuracy, hold-out and refinement come from the unchanged records 488–490.

**What counts.**
- The card is CLAIMABLE only if score.py says so, with every point's spread ≤ 5 % and the controls standing.
- If it is NOT CLAIMABLE, v9 stays NOT CLAIMABLE. This is the final attempt: no further re-time.
- The v8 headline stays in either case unless Aniruddh switches.
