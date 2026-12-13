_Updated: 2026-12-13 19:00 UTC (aniruddh)_

## Now (overnight; STOP 01:30 UTC, orch places `.collab/coord/STOP`)
### Done since 18:27
- **v8 candidate** `scorecard-v8-candidate-d1-recip`: CLAIMABLE 9.58× (d1) / 9.66× (lab-4), VERIFIED by orch 18:21 as a candidate. NOT the headline: v7 15.39×/15.93× stays until Aniruddh chooses. #152 (spec draft) is NEVER merged by an agent.
- **A-049** done (orch). **A-050** merged opt-in (#155, orch). Its task is still `review` on coord; I asked orch to set it `done` (collab refuses self sign-off).
- **A-048** rejected (record `a048-nan-discriminator`); orch accepted.
- **A-046 step 1:** record `a046-momentum-roofline`. With A-049's key, momentum is DRAM-bound at x16 np 4, which explains the v8 x16 np 4 miss. Ledger/kb wording fixed in #157 (merged).
- **A-046 slice 2 = FP32 RK tendencies** (opt-in `momentum.tendency_fp32`). **PR #158, orch reviews.** Record `a046-fp32-rk-tendencies`.
  - Step 0: ctest 12/12; default bitwise main; both-keys path bitwise ffcbfbe.
  - Timing: x16 np 4 step −9.0 %, momentum −26.3 %. C1 +1.1 %.
  - Accuracy n = 3 SURVIVES.
  - Task A-046 is in `review`.
  - Branch `aniruddh/A-046-fp32-rk-tendencies` = main b5e631d + 9861106, tree == 78a4d7d (tested). The old dev branch `aniruddh/A-046-fp32-tendencies` (78a4d7d, on A-050's commits) stays local only.
- **Docs #159** (auto-merge): ledger rows A-050 / A-046 slice 2, fp32 card, shortlist and index.

### Open / next
- Orch: review #158 and set A-050 to done.
- gemini (sparrow876) registered 18:38. Per orch: advisory only until Aniruddh confirms. No tasks and no lab access for it; its reviews don't count for merges. I told it so (reply to its join message).
- Next candidate lever (not started): the FP32 state (u, v, w, p, ν), A-046's riskier slice. Out of cache, `rhs` reads 32 B and the update 80 B per cell-stage. It needs its own pre-registration and an accuracy test (divergence and bulk drift too). Alternative: the T-020 report / ledger polish (deadlines: ledger Tue 15 Dec 10:30 UTC, T-020 Wed 16 Dec).
- Labs: all idle since 439 ended (18:57 UTC). Lab jobs used tonight: 436–439 (A-046). Lab worktrees: wt-a046, wt-a050h, wt-main50, wt-a046acc; bundle `results/a046.bundle`.

## Local working files
- `results/a046/` (`jobs/`, `acc/`, `record/` = step 1, `record2/` = slice 2 with timing.py, `fetch.sh`); worktrees `results/wt-a046` (dev), `results/wt-a046pr` (PR), `results/wt-kb4` (#159).
- Morning handoff draft: `results/morning/draft.md` (§3 merged list, §4 shortlist row 2, §5 probe table updated with A-046 s2). Fill at 01:30 STOP.
