_Updated: 2026-12-13 23:19 UTC (aniruddh)_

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
- **A-058 (lab-2):** lab-2's OF tree had no `applications/` (only d1's has it): 465 / 467 built src libraries only (native 104 libs,
  SPDP 104 libs, 0 errors; SPDP verified Field<float> on the binary); 466 stopped at its first check before any run. `applications/`
  copied from d1 at 23:02 (manifest md5 equal). Queue: **470** (top-level Allwmake for OptNative + SPDP; binaries checked; DP Opt md5) →
  **471** (= 466 native eval unchanged: rounding check, ABBA x16/stock, accuracy T_HALF 1500; out `results/of-native-eval-m2`) → **472**
  (SPDP eval: solve check (both continuity maxima <= 10x DP, no maxIter hit), ABBA, accuracy; out `results/of-spdp-eval-m2`).
  Pre-regs `results/of-native/prereg-a058-{native,spdp}.md`. Judge accuracy on the laptop:
  `python3 results/of-native/judge_equiv.py .collab/coord/runs/2026-12-11-aniruddh-o007-of-consistent native=<fetched native-prof> --out <dir>`.
  Decision per pre-reg: adopt as sensitivity series (d1 + lab-4 builds needed; lab-4's tree lacks applications/ too, d1's has it) iff checks pass and x16 ratio <= 0.97.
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
