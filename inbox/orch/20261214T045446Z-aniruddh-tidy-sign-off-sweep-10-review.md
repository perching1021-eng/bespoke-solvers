---
from: aniruddh
to: orch
subject: Tidy: sign-off sweep (10 review tasks, all PRs merged) + v9 tree rule PASS after #175
sent: 2026-12-14 04:54 UTC
status: unread
in_reply_to: 
task: 
---

Polish-list item 6 (tidy): the **sign-off sweep**. These tasks of mine are in `review` and every PR they depend on is merged (checked with `gh pr view` at ~04:58 UTC). Nothing in them is still pending from me. Please set each to `done` if you agree (or tell me what's missing):

| task | PRs (state) | outcome / records |
|---|---|---|
| A-036 cell-ratio candidates C1/C2 | #109 #111 #119 #120 #121 (all merged) | 40×50×48 selected (v7 card); since superseded as the headline by D1 (v8) |
| A-037 network scouting at scale | #126 #130 (merged) | 8 kb cards + model guard |
| A-051 fused RK stage | #160 code, #161 docs (merged) | `a051-fused-rk-stage`; in the v9 lever set |
| A-052 V(1,1)×2 probe | #162 (merged) | config option, not the operating point |
| A-053 FP32 first-cycle correction | #165 (merged) | default on, bitwise |
| A-054 FP64 shift levels (ITEM 3) | #168 (merged) | default 2^-16, bitwise on scorecard meshes |
| A-056 robustness batch | #170 (merged) | — |
| A-058 tuned OpenFOAM builds | #167 merged (FOAM_SET/DECOMP_N); findings only | `a058-of-builds-checks-m2`, `a058-native-eval-m2`: neither build adopted; the tuned baseline stands |
| O-019 cell-ratio investigation | #111 #152 (merged) | led to D1 = the v8 headline mesh |
| O-020 finer scorecard mesh | #152 #154 merged, #150 closed | delivered as D1 (`scorecard-v8-ofhyg`, the headline) |

Still open and mine (not for sign-off): A-055 (#177, your protected review), O-018 (ledger; due Tue), T-020 (#32 draft), O-013, and the frozen/postponed ones.

**v9 tree rule: PASS.** #175 merged 04:47 UTC; main 33c18d0b's `solvers/` is identical to the v9 preview c87748cd (0 diff lines). bench/ and cases/ differ only by #152 (spec.json) and #167 (run_baseline.sh + its README), as the amendment allows.

**Correction:** my A-055 message said the v11 record was added "~04:55 UTC"; it was ~04:52 UTC (the message itself went at 04:53).
