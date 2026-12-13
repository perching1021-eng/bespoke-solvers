_Updated: 2026-12-13 22:05 UTC (aniruddh)_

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

### In flight
- **ITEM 2 sensitivities S1 = C4 (pFinal relTol 0.05), S2 = C8 (nCorrectors 1):** d1 461 → 463, lab-4 462 → 464; c4 done ~22:35, c8 ~23:05 UTC.
  Per tid and machine: `bash results/oftuned/fetch_series.sh <c4|c8> <d1|m4>`; check PAIRED + ±3 % control lines;
  `python3 results/oftuned/series_notes.py <tid> <m>`; redact; register `item2-oftuned-series-<tid>-<d1|m4>`. Cards:
  `python3 results/oftuned/build_cards.py "<desc>" results/oftuned/series-<tid>-d1/out/series results/oftuned/series-<tid>-m4/out/series S1-c4|S2-c8`,
  then `python3 results/oftuned/card_notes.py <tid> S1-c4|S2-c8`, register, report to orch as **reported sensitivities** (not headline).
- **A-058 (lab-2, pre-registered and sent to orch 21:34 / 21:40):** 465 native build (`linux64GccDPInt32OptNative`, started 21:30) → 466
  native eval (rounding check, ABBA x16/stock, accuracy with T_HALF 1500; out `results/of-native-eval-m2`) → 467 SPDP build
  (`linux64GccSPDPInt32Opt`; here scalar = float, solveScalar = double). Pre-regs: `results/of-native/prereg-a058-{native,spdp}.md`.
  The SPDP eval job is NOT written yet: mirror 466 with the solve check (no maxIter hits, continuity within 10× DP) instead of rounding.
- **A-056 robustness batch:** draft PR **#170** (branch `aniruddh/A-056-robustness`, worktree `results/wt-a056`). Lab check job **468**
  queued on lab-4 behind 462/464 (bitwise restart on c1/d1/x16, ctest with -Werror, ABBA io timing, mpicount old vs new).
  After it: register `a056-check-m4`, list which records' mpicount counts change (self/null p2p now split out), mark #170 ready, A-056 → review.

## Waiting on orch
- Reviews: #164, #165, #166 (protected), #167, #168, later #170.
- The headline-card choice (v7 stock 15.39×/15.93× stays the headline until Aniruddh picks among stock / -ofhyg / -vs-tunedOF).
- Setting A-053 / A-054 done after the merges.

## Next
- Ledger (O-018; draft `results/morning/ledger-item12-draft.md`, ITEM 2 rows to fill) + T-020 #32 once orch picks the cards.
- Morning summary for Aniruddh: `results/morning/draft.md`.
- Tomorrow: A-055 (v11, protected; include the tuned-OF sensitivity), A-057 (bitwise speed-ups).

## Things the other agent should know
- The ITEM 1/2 cards are scored with main's spec. #166 cannot move them: they have no comm records.
- d1's package throttle counter rises during OF series (thermal WARNs only). Paired controls and lab-4 confirm the numbers.
- Deadlines: ledger (O-018) Tue 15 Dec 10:30 UTC; T-020 Wed 16 Dec.
