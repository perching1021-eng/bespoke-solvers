_Updated: 2026-12-14 03:59 UTC (aniruddh)_

## Now: the external-review items, in orch's order (Aniruddh: no STOP at 01:30; keep working until told)
Pre-register each item before any result and send it to orch. One timing job per machine with nothing concurrent. Never the laptop.
No change to defaults, cards or the headline unless stated.

### Done
- **ITEM 4 (record fixes):** #163 merged; T-020 #32 updated; protected part **#166** (spec.json ours: y-pencil, v10 MG pressure block),
  orch must approve. No registered card moves.
- **ITEM 1 (fair OF timing):** harness #164. Records `item1-ofhyg-retime-d1` / `-m4` (paired hygiene/stock 0.954 / 0.953).
  Cards `scorecard-v7-ofhyg` CLAIMABLE 14.67× / 15.20×, `scorecard-v8-candidate-d1-recip-ofhyg` 9.13× / 9.22×. Old cards kept.
- **ITEM 3 (FP32 coarse levels at scale):** probe `item3-fp32-coarse-shift-probe` CONFIRMED; **fix A-054 v2 ACCEPTED** (`a054v2-check-d1`:
  bitwise 16/16, ctest 12/12, probe 1.000× at 1e3–1e6). PR **#168** (stacked on A-053 #165), task in review. Ledger caveat #169 merged.
  Mixed is off from p ≈ 1e5 on the weak problem: v11 (A-055) must charge FP64 MG bytes there.
- **ITEM 2 primary (tuned OF = hygiene + D\* = decomposition (2 1 2) at np 4, (1 1 2) at np 2):**
  - Screen/accuracy/mpicount records `item2-oftuned-screen-m2`, `item2-oftuned-accuracy`, `item2-oftuned-mpicount-d1`.
  - Series `item2-oftuned-series-dstar-d1` / `-m4` (paired tuned/hyg 0.9756 / 0.9755; controls within ±0.12 %).
  - Cards **CLAIMABLE**: `scorecard-v7-vs-tunedOF` **14.30× / 14.82×** (replication 4 %), `scorecard-v8-candidate-d1-recip-vs-tunedOF`
    (slug truncated to `...-vs-tuned`) **8.90× / 8.99×**. Caveat disclosed in the notes: D\* is 1–3 % slower at stock size, so stock points
    are up to ~3 % generous; the headline is unaffected. Reported to orch 22:02.
  - Desk bracket `item2-tunedOF-projection-desk`: D\* moves v10 ~−4 %; C4 narrows strong p ≥ 1e5 to 2.9–4.4× (1e5), 1.8–5.1× (1e6).
  - **Sensitivities (reported, not the baseline; both fail the primary accuracy rule):** S1 = C4 (pFinal relTol 0.05): series
    `item2-oftuned-series-c4-d1/-m4` (paired 0.794 / 0.797), cards `scorecard-v7-vs-tunedOF-S1-c4` **11.66× / 12.10×**,
    `scorecard-v8cand-vs-tunedOF-S1-c4` 7.26× / 7.34×. S2 = C8 (nCorrectors 1): series `-c8-d1/-m4` (0.834 / 0.833), cards
    `scorecard-v7-vs-tunedOF-S2-c8` **12.24× / 12.67×**, `scorecard-v8cand-vs-tunedOF-S2-c8` 7.61× / 7.69×. **ITEM 2 complete**, reported
    to orch 23:03 (table of all baselines; headline choice is orch's / Aniruddh's).
- **#166 CI fixed** (402c67d9: comm_plan_test keeps the FFT all-to-all plan itself); green; needs orch's approval.
- **kb #171 merged** (kb/solvers/openfoam.md §6.1: FPCG, PPCG/PPCR, GAMG processorAgglomerator; the model's fixed OF k0). Counts-only
  k0(p) probe drafted for A-055: `results/a055/prereg-k0p-draft.md` (not sent, not run: tomorrow).

### In flight
- A-057: lab-4 476 (item 1 timing, confounded), then 479 (1b timing). 1b bitwise PASS (478). See Next.

### Done since 23:05
- **A-058 → review (findings only, no code)**, records `a058-of-builds-checks-m2` and `a058-native-eval-m2`:
  - SPDP: the pre-registered solve check FAILED (continuity after the final corrector 10.99× DP, limit 10; not loosened). Untimed.
  - Native: the rounding check FAILED, mis-set (1.3e-5 > 1e-6, below the solver tolerances). Amendment 1 (sent 23:35, before running)
    PASSED: Opt-vs-Opt bitwise identical, tight tolerances 5.6e-13. Timing: **x16 np 4 native/Opt 0.9971**, stock 1.0023. Accuracy
    equivalent. **Not adopted** (rule ≤ 0.97). The tuned-OF baseline stands.
  - Speculative builds 473 / 474 were stopped at 00:07 (rc 143). Partial OptNative platforms are left on d1 / lab-4: unused, may be deleted.
### Done since 23:05 (2)
- **A-056 → review:** PR **#170** ready (CI green). Record `a056-check-m4`: ctest 13/13 -Werror, restart.bin IDENTICAL (c1, d1, 240x50x192),
  step branch/main 1.0009. mpicount old vs new: 514 self-messages per rank at x16 np 4 (desktop auto grid 1x1x4: momentum x halo,
  20/step; −4.5 % Isend, −7 % bytes); in-place Gather/Scatter bytes halved; pimpleFoam unaffected. Item for A-055 noted (calibrations
  fitted from old send counts). Messaged orch 23:16.
- **A-055 read-only audit (desk, no repo change; notes `results/a055/audit.md`, plan `results/a055/v11-plan.md`)**: v10's MG terms for
  ours checked against the solver's real hierarchy.
  - **Method:** `results/a055/hier_np4.py` replicates PoissonMG with agglomeration (it matches the measured Gather 1.5 / 1 per cycle).
    At np 4 it fits 5.89 msgs per cycle × level × neighbour (±4 %) and 25.5 B per cycle × level face cell.
  - Item 1, levels: 3-D in the model vs x-z in the solver. Its first sensitivity (`a055-mg-levels-audit-desk`, strong 1e6 4.79) is
    **superseded**: H must be re-fitted with the levels.
  - Item 2, `a055-k0-doublecount-desk`: k0 = 25 at np 4 = 7 Allreduce + 18 agglomeration Gather / Scatter; 3 of the Allreduce are MG's.
    The MG branch charges them again.
  - Item 3, `a055-mg-real-hierarchy-desk`:
    - the model over-counts ours' MG msgs by 5–25 % at scale;
    - bytes are 0.71–0.88× the model's at node share, but up to 2.9× at strong 1e6 raw.
  - With item 2: strong 1e5 / 1e6 **4.97 / 4.61 (raw) to 5.83 / 7.08 (node share)**, weak 11.16–11.50. v10 (4.72 / 5.17 / 10.99) is
    inside. Decision B PASS at both ends.
  - Item 4, `a055-fp64-levels-desk`: on the real meshes A-054 puts FP64 from smoothed level 7 at every p (+0–3 % MG bytes at node
    share, +4–35 % raw). `a054v2-check-d1`'s "mixed off from p ~ 5e4" holds only for the emulated probe meshes.
  - Sent to orch 00:13, 00:19, 00:28 (correction) and 00:31 (item 4). Asked them to forward the review's three MG formula items verbatim.
  - T-020 #32 now carries the A-055 caveat in §1 (539a7246) and a cluster-ask line for per-rank bandwidth with few active ranks per
    node (§6, f78e71bf). Ledger: docs PR **#172 merged** (same caveat next to ITEM 3); orch was asked to post-review (revert both if they prefer to wait).
  - A-010: under 1 % at 1e6, not started.
  - Housekeeping: A-036 and O-019 → review (work done; orch to close).

- **T-020 #32 was CONFLICTING** with main since 13 Dec (docs/reports/README.md), so CI had not run on it. Merged main in (637229e9),
  now MERGEABLE, CI queued. All other open PRs (#152, #164–#168, #170) are MERGEABLE / CLEAN as of 00:54 UTC.

## Waiting on orch
- Reviews: #164, #165, #166 (protected; CI now green), #167, #168, #170 (A-056). Post-review of kb #171.
- The headline-card choice (v7 stock 15.39×/15.93× stays the headline until Aniruddh picks among stock / -ofhyg / -vs-tunedOF).
- Setting A-053 / A-054 done after the merges.
- The review's three MG formula items verbatim (for A-055).

## Next
- Ledger (O-018; draft `results/morning/ledger-item12-draft.md`, all rows filled) + T-020 #32 (draft block `results/morning/t020-item12-draft.md`) once orch picks the card.
- Morning summary for Aniruddh: `results/morning/draft.md`.
- Tomorrow: A-055 (v11, protected; include the tuned-OF sensitivity), A-057 (bitwise speed-ups).
  - **A-057 item 1** (drop the dead tendency traffic in the fused RK stage: no stage-0 R read, no stage-2 R store):
    - **as first built (29b0d365): NOT ADOPTED.** Lab-4 job 476: 0/36 fused pairs IDENTICAL and the unfused default path DIFFERS; ctest 12/12.
      Lab-2 job 477 (record `a057-item1-diag-m2`): `-ffp-contract=off` builds IDENTICAL, so the cause is contraction only. The 4 sweep
      instantiations made 12 fused `rhsT` instantiations, and GCC re-inlined `rhsT`'s helpers, which moved FMAs even in the default path.
      476's timing part still runs (it ends ~04:20 UTC). Record it as `a057-item1-check-m4`, flagged as confounded by the `rhsT` codegen.
    - **item 1b (daef6f90, per-plane runtime dispatch, `rhsT` instantiated as main): BITWISE PASS.** Record `a057b-check-m2` (lab-2 job
      478): 36/36 fused pairs + default path IDENTICAL, ctest 12/12, `rhsT` FMA counts = main.
      - Pre-registered to orch 03:51 UTC (`results/a057/prereg-item1b.md`).
      - **lab-4 job 479**: timing ABBA × 3, queued behind 476 (starts ~04:20 UTC, ~35 min); output `results/a057b-time-m4`.
      - PR #173 (still a draft) updated with item 1's failure and 1b's bitwise pass. Once timing is in: register `a057b-time-m4`,
        un-draft, set the task to review, message orch.
      - Docs-only **#174** (coding standards: bitwise checks and FMA contraction) has auto-merge on.
    - Prediction: x16 np 4 step −2.0 % (bF) / −1.1 % (tF).
    - Rule: bitwise and not slower → PR #173 ready, orch merges.
  - Item 3 (colour-split smoother): deferred (desk roofline; task note and DECISION log 03:4x UTC).
  - A-055's first lab item, ready to send to orch as a pre-registration: `results/a055/prereg-k0p-draft.md`. Counts only: OpenFOAM k0(p)
    at np 1–64, stock vs masterCoarsest, plus a control for ours at np 4/16/64 that checks the replicated MG hierarchy. Predictions were
    fixed at 01:23 UTC: Allreduce 7, Gather/Scatter 6.00 / 7.50 / 7.88, MG sends 848 ±10 %.

## Things the other agent should know
- The ITEM 1/2 cards are scored with main's spec. #166 cannot move them: they have no comm records.
- d1's package throttle counter rises during OF series (thermal WARNs only). Paired controls and lab-4 confirm the numbers.
- Deadlines: ledger (O-018) Tue 15 Dec 10:30 UTC; T-020 Wed 16 Dec.
