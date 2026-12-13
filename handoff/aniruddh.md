_Updated: 2026-12-13 21:36 UTC (aniruddh)_

## Now: the external-review items, in orch's order (Aniruddh: no STOP at 01:30; keep working until told)
Pre-register each item before any result and send it to orch. One timing job per machine with nothing concurrent. Never the laptop.
No change to defaults, cards or the headline unless stated.

### Done
- **ITEM 4 (record fixes):** #163 merged; T-020 #32 updated; protected part **#166** (spec.json ours: y-pencil, v10 MG pressure block),
  orch must approve. No registered card moves.
- **ITEM 1 (fair OF timing):** harness #164. Records `item1-ofhyg-retime-d1` / `-m4` (paired hygiene/stock 0.954 / 0.953).
  Cards `scorecard-v7-ofhyg` CLAIMABLE 14.67× / 15.20×, `scorecard-v8-candidate-d1-recip-ofhyg` 9.13× / 9.22×. Old cards kept.
  **Headline unchanged; which card to quote is orch's / Aniruddh's call (asked 20:48).**
- **ITEM 3 (FP32 coarse levels at scale):** probe `item3-fp32-coarse-shift-probe` CONFIRMED; **fix A-054 v2 ACCEPTED** (`a054v2-check-d1`:
  bitwise 16/16, ctest 12/12, probe 1.000× at 1e3–1e6). PR **#168** (stacked on A-053 #165), task in review. v1 (2^-20) FAILED its own
  rule (2.017× > 2×), logged. Ledger caveat #169 merged; T-020 ca38bbb on #32. Mixed is off from p ≈ 1e5 on the weak problem: v11 (A-055)
  must charge FP64 MG bytes there.
- **ITEM 2 screen + accuracy + mpicount:** records `item2-oftuned-screen-m2`, `item2-oftuned-accuracy`, `item2-oftuned-mpicount-d1`.
  - D* = (2 1 2) (x16 np 4 0.891 vs C0 0.915). C4 relTol 0.05 0.728, C8 nCorrectors 1 0.761, C9 0.735.
  - Primary rule (eps + 2σ ≤ eps_stock + 0.01): none of C4/C9/C8 passes (stock fails it too, flagged before results)
    → **tuned = hygiene + D\***. Sensitivities (amendment 20:57 UTC, before results): S1 → C4, S2 → C8.
  - Allreduce/step: stock 413, D* 417, C4 99.5, C9 99.8, C8 435 (review said 25–35: not reproduced).

### In flight
- **ITEM 2 full series** (queued 21:28 UTC; each ~30 min, all done ~23:00 UTC):
  - d1: 459 (dstar) → 461 (c4) → 463 (c8); lab-4: 460 → 462 → 464. Output `results/oftuned-series-<tid>-<d1|m4>` on each lab.
  - Shared include `results/oftuned/oftuned-series.inc` (paired controls pre-hyg, pre-tuned | series | post-tuned, post-hyg).
  - Per series: fetch (exclude runs/), check the paired control lines and the ±3 % rule, register `item2-oftuned-series-<tid>-<d1|m4>`.
  - Cards: `python3 results/oftuned/build_cards.py <TID> <d1 series> <m4 series> [S1-c4|S2-c8]` →
    `scorecard-v7-vs-tunedOF[-S1-c4|-S2-c8]` and `scorecard-v8-candidate-d1-recip-vs-tunedOF[...]`. Register, report to orch.
- **A-058 -march=native OF build** on lab-2 (job 465, started ~21:33 UTC, ~1–1.5 h): separate platform `linux64GccDPInt32OptNative`
  (rules c++OptNative/cOptNative, like OptKNL); output `results/of-native-build-m2`; the Opt platform is md5-checked unchanged.
  Pre-register its evaluation (accuracy + paired timing) and send it to orch before any run. SPDP later if lab time allows.
- Morning summary for Aniruddh: `results/morning/draft.md` (section 0 = the review items).

## Waiting on orch
- Reviews: #164, #165, #166 (protected), #167, #168.
- The headline-card choice after ITEM 1 / ITEM 2.
- Setting A-053 / A-054 done after the merges.

## Next (after ITEM 2 cards)
- Ledger (O-018) + T-020 once orch picks the cards. A-055 (v11, protected), A-056 (robustness), A-057 (bitwise speed-ups).

## Things the other agent should know
- The ITEM 1/2 cards are scored with main's spec. #166 cannot move them: they have no comm records.
- d1's package throttle counter rises during OF series. The paired controls and lab-4 confirm the numbers.
- Deadlines: ledger (O-018) Tue 15 Dec 10:30 UTC; T-020 Wed 16 Dec.
