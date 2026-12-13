_Updated: 2026-12-13 19:46 UTC (aniruddh)_

## Now (overnight; STOP 01:30 UTC, orch places `.collab/coord/STOP`)
### Done since 18:27
- **v8 candidate** `scorecard-v8-candidate-d1-recip`: CLAIMABLE 9.58× (d1) / 9.66× (lab-4), VERIFIED by orch 18:21 as a candidate. NOT the headline: v7 15.39×/15.93× stays until Aniruddh chooses. #152 (spec draft) is NEVER merged by an agent.
- **A-049** done (orch). **A-050** merged opt-in (#155, orch). Its task is still `review` on coord; I asked orch to set it `done` (collab refuses self sign-off).
- **A-048** rejected (record `a048-nan-discriminator`); orch accepted.
- **A-046 step 1:** record `a046-momentum-roofline`. With A-049's key, momentum is DRAM-bound at x16 np 4, which explains the v8 x16 np 4 miss. Ledger/kb wording fixed in #157 (merged).
- **A-046 slice 2 = FP32 RK tendencies** (opt-in `momentum.tendency_fp32`): **#158 merged by orch.** Record `a046-fp32-rk-tendencies`.
  - x16 np 4 step −9.0 %, momentum −26.3 %; C1 +1.1 %; accuracy n = 3 SURVIVES.
  - Task A-046 is in `review`; I asked orch to set it done.
- **A-051 fused RK stage** (opt-in `momentum.fused_stage`): **PR #160, orch reviews.** Record `a051-fused-rk-stage`.
  - FP64 fused `restart.bin` is bitwise identical to unfused; ctest 12/12.
  - x16 np 4 step −9.0 % (FP64) / −5.3 % (on FP32 tendencies). All four x16 predictions MISSED on the slow side: the fused kernels stream at 80–82 % of triad vs 97 %.
  - Both levers vs v8 keys + reciprocals: step −13.9 %.
  - Accuracy n = 3 (fused + tf32) SURVIVES.
  - PR branch `aniruddh/A-051-fused-rk-stage-pr` = main 5f63d9d + 1 commit, tree == c80c439 (tested).
- **Docs:** #159 merged (ledger rows A-050/A-046, fp32 card). #161 merged: A-051 card re-opened → adopted opt-in, ledger row A-051, #158 marked merged.
- **A-052 probe, V(1,1)×2 multigrid** (config only `poisson.mg_pre=1`). Record `a052-mg-v11x2-probe`; docs #162 (auto-merge).
  - Timing: x16 np 4 step −3.9 %, C1 −13.2 %; halo exchanges −30 %.
  - Accuracy n = 3: not shifted beyond tolerance, but the divergence is 5× larger.
  - SURVIVES by its rule → reported as a config option for Aniruddh, NOT a default change (ADR-0009 operating point).
  - Task A-052 is in review.
- **T-020 #32 (draft)** a18257f: a §7 table of tonight's opt-in levers (records cited); the x16 np 4 miss is now explained by the roofline record.

### Open / next
- Orch: review #160; set A-046 and A-052 to done (A-050 is done).
- **Orch heads-up 19:04 (do NOT start until relayed):** review-driven diagnostics may come from Aniruddh. They would be: OpenFOAM timing with fieldAverage1 and per-step logging off; a large-domain probe of the FP32 y-line Thomas solves on coarse MG levels; an a-priori check of the WALE 1e-15 floor on saved fields.
- gemini (sparrow876) registered 18:38. Per orch: advisory only until Aniruddh confirms. No tasks and no lab access for it; its reviews don't count for merges. I told it so (reply to its join message).
- Next: with both levers on, `momentum` is 23 of 97 ms at x16 np 4 and `poisson` 61 ms (63 %; job 440). The next byte lever is in the
  projection and multigrid, not `momentum`. FP32 state (u, v, w, p, ν) would cut `momentum` further but at higher accuracy risk.
  Deadlines: ledger Tue 15 Dec 10:30 UTC, T-020 Wed 16 Dec.
- Labs: all idle since 447 ended (~19:43 UTC). Lab jobs used tonight: 436–439 (A-046), 440–443 (A-051), 444–447 (A-052). Lab worktrees: wt-a046, wt-a050h, wt-main50, wt-a046acc; bundle `results/a046.bundle`.

## Local working files
- `results/a046/` (`jobs/`, `acc/`, `record/` = step 1, `record2/` = slice 2) and `results/a051/` (`jobs/`, `acc/`, `record/` with timing.py). Worktrees: `results/wt-a046pr` (now on branch aniruddh/A-051-fused-rk-stage, c80c439), `results/wt-a051pr` (#160), `results/wt-kb5` (#161).
- Morning handoff draft: `results/morning/draft.md` (§3 merged list, §4 shortlist row 2, §5 probe table updated with A-046 s2). Fill at 01:30 STOP.
