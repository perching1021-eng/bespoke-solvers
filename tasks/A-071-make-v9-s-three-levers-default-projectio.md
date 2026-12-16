---
id: A-071
title: Make v9's three levers default: projection.reciprocal, momentum.tendency_fp32, momentum.fused_stage (HUMAN DECISION 16 Dec)
status: done
owner: aniruddh
phase: 1d
module: solvers/channel395/src/case
depends: []
created: 2026-12-16 by aniruddh
updated: 2026-12-16
---

**HUMAN DECISION 1** (Aniruddh ~07:05 UTC 16 Dec, relayed by orch 07:06; bug-fix-round scope lifted for this item):
make v9's three levers the default, as a code PR that orch reviews and merges.
- `projection.reciprocal` (A-050), `momentum.tendency_fp32` (A-046) and `momentum.fused_stage` (A-051) default to true. Each key stays,
  and `=false` restores today's path.
- Evidence already in hand: the v9a2 card (`scorecard-v9-d1-levers-ofhyg-a2`) and `a063-regate-v9keys-lab-12900k-4`. No new accuracy
  campaign.
- Proof in the PR: new defaults vs main's old defaults plus the three keys set true give a bit-for-bit identical restart.bin on
  60x50x48, np 1 and np 4. Also: the three keys `=false` vs main's defaults, and the v9 keys branch vs main.
- Tests: update the ones that pin the old defaults; add a new one only if the off path would go untested.
- Docs in the same PR: `case/README.md` ("default since 2026-12-16"), the `channel.hpp` and `main.cpp` key comments, a ledger line, the
  kb card statuses. ADR-0006's kernel row is protected and goes in a separate PR.
Then: HUMAN DECISION 2, v11b (a separate task; pre-register to orch first).

## Notes log
- 2026-12-16 07:09 UTC aniruddh: created
- 2026-12-16 07:09 UTC aniruddh: claimed
- 2026-12-16 07:14 UTC aniruddh: 07:15 UTC: draft PR #213 (bc7667e8); host6 job 018-P-a071-check (slot P, package 0) running since 07:13, output host6 results/a071-check/; orch synced.
- 2026-12-16 07:32 UTC aniruddh: 07:32 UTC: host6 job 019 (4deea94a): ctest 14/14, bitwise proof/off/v9 np 1+4 IDENTICAL. Added 9a52730f (restart check compares precision keys with true/false as 1/0; a default prints '1', a --set 'true'; spurious 'not a bitwise continuation' after the flip). host6 job 020 re-checks 9a52730f + 4 restart continuations. Evidence copied to results/a071ev.
- 2026-12-16 07:38 UTC aniruddh: claimed -> review -- PR #213 ready 07:4x UTC (bc7667e8 + 4deea94a + 9a52730f). host6 jobs 018-020: bitwise proof/off/v9 np 1+4 IDENTICAL x3; ctest 14/14 on 4deea94a and 9a52730f; restart-warning cases 4/4 PASS. #214 (ADR-0006) approved by orch, merge after #213.
- 2026-12-16 07:48 UTC aniruddh: Run record pushed: runs/2026-12-16-aniruddh-a071-defaults-bitwise-host6 (jobs 018-020 evidence); #213 body cites it.
- 2026-12-16 07:54 UTC aniruddh: review -> done -- orch reviewed and squash-merged #213 (main 02ce7f79, 07:52 UTC) and asked me to merge #214 and set A-071 done (msg 07:52). #214 merged bd5b3db6. Record runs/2026-12-16-aniruddh-a071-defaults-bitwise-host6.
