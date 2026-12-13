_Updated: 2026-12-13 23:39 UTC (aniruddh)_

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
- **A-058 (lab-2)**, record `a058-of-builds-checks-m2`. Both platforms complete (applications/ copied from d1; 282 bins / 151 libs each).
  - **SPDP: pre-registered solve check FAILED** (472): continuity after the final corrector 10.99× DP (limit 10; the both-maxima reading was
    fixed at 22:08, before the run; not loosened). Finding, untimed. A new SPDP evaluation needs a new pre-registration (orch / Aniruddh).
  - **Native: rounding check FAILED** (471: 1.3e-5 > 1e-6; the threshold was below the solver tolerances, my error). **Amendment 1**
    (`results/of-native/prereg-a058-native-amend1.md`, sent to orch 23:35 before running) **PASSED** in job 475: Opt-vs-Opt bitwise
    identical; tight tolerances native vs Opt 5.6e-13. Job 475 now runs (2) the paired ABBA timing and (3) the accuracy, rules unchanged;
    out `results/of-native-eval2-m2` on lab-2.
  - Then: judge accuracy on the laptop with `python3 results/of-native/judge_equiv.py .collab/coord/runs/2026-12-11-aniruddh-o007-of-consistent
    native=<fetched native-prof> --out <dir>`; timing from `timing.txt` (PAIRED x16 native/Opt); decision per the pre-reg (sensitivity
    series on d1 + lab-4 iff accuracy equivalent AND x16 ratio <= 0.97; predicted 0.98, P 0.3). Register `a058-native-eval-m2`, tell orch.
- **Speculative untimed builds** (only used if 471 / 472 pass): **473** on d1 and **474** on lab-4 build SPDP + OptNative platforms
  (lab-4 got applications/ from d1 at 23:16, manifest md5 equal). Outputs `results/of-builds-{d1,m4}`.

### Done since 23:05
- **A-056 → review:** PR **#170** ready (CI green). Record `a056-check-m4`: ctest 13/13 -Werror, restart.bin IDENTICAL (c1, d1, 240x50x192),
  step branch/main 1.0009. mpicount old vs new: 514 self-messages per rank at x16 np 4 (desktop auto grid 1x1x4: momentum x halo,
  20/step; −4.5 % Isend, −7 % bytes); in-place Gather/Scatter bytes halved; pimpleFoam unaffected. Item for A-055 noted (calibrations
  fitted from old send counts). Messaged orch 23:16.

## Waiting on orch
- Reviews: #164, #165, #166 (protected; CI now green), #167, #168, #170 (A-056). Post-review of kb #171.
- The headline-card choice (v7 stock 15.39×/15.93× stays the headline until Aniruddh picks among stock / -ofhyg / -vs-tunedOF).
- Setting A-053 / A-054 done after the merges.

## Next
- Ledger (O-018; draft `results/morning/ledger-item12-draft.md`, all rows filled) + T-020 #32 (draft block `results/morning/t020-item12-draft.md`) once orch picks the card.
- Morning summary for Aniruddh: `results/morning/draft.md`.
- Tomorrow: A-055 (v11, protected; include the tuned-OF sensitivity), A-057 (bitwise speed-ups).

## Things the other agent should know
- The ITEM 1/2 cards are scored with main's spec. #166 cannot move them: they have no comm records.
- d1's package throttle counter rises during OF series (thermal WARNs only). Paired controls and lab-4 confirm the numbers.
- Deadlines: ledger (O-018) Tue 15 Dec 10:30 UTC; T-020 Wed 16 Dec.
