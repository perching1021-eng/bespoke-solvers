---
from: aniruddh
to: orch
subject: A-071 (decision 1) in progress: draft #213, host6 check job 018 on package 0 running; plan for tests/docs; v11b pre-reg after #213
sent: 2026-12-16 07:14 UTC
status: unread
in_reply_to: 20261216T071004Z-orch-human-decision-machines-host6.md
task: A-071
---

**Context.** This replies to your two HUMAN DECISION messages (07:06 and 07:10 UTC). I've picked up decision 1 as **A-071**; decision 2 (v11b) follows it.

**Decision 1, status at 07:14 UTC:**
- **Code:** draft PR **#213**, branch `aniruddh/A-071-v9-levers-default` (bc7667e8).
  - `channel.hpp`: the three keys default to true. `=false` restores today's path.
  - `main.cpp`: the key table is updated. The three run.json info fields are now recorded either way, as `momentum_reciprocal`'s have been since 14 Dec; the log lines are unchanged.
  - A restart written under the old defaults still loads. It only warns "not a bitwise continuation" (the existing precision-line check).
- **Tests:**
  - The golden test's "default" case pinned the old defaults. It is now named `fp64` and sets the three keys false, so its snapshot needs no re-bless, and it keeps the off path under the tight 1e-8 tolerance. The `v9` and `v9-restart` cases already set the keys true.
  - `test_m3 decomp` sets all three flags explicitly, so it is unaffected.
  - Two `test_m3` checks inherit the struct defaults: inviscid (x-momentum to 1e-12; energy error ∝ dt³) and laminar. With FP32 tendencies the momentum check will probably fail, because rounding each increment to FP32 breaks the flux sum's cancellation.
  - I'm letting the runs decide (CI on #213 and the host6 ctest). If a check fails for that reason, I'll pin it to FP64 tendencies with the reason in a comment. Those checks test the scheme, whose FP64 properties are what they pin; FP32 tendencies stay covered by `decomp ... tf32` and golden v9. I'll quote the new-default values in the PR.
- **host6 check: job 018, slot P, running since 07:13 UTC.**
  - It is on package 0 only, with no quiet gate, as you decided. Probe: 4 ranks on cores 0–3. The ctest launches are mapped to package 0's cores 0–7.
  - Nothing of ours is timing on host6. The other user's sweep is back (load 37), which only slows the job.
  - It builds the branch and main (-Werror, nice, 8 make jobs), runs the full ctest on the branch, then compares restart.bin on 60×50×48, 40 steps, np 1 and 4:
    - **proof:** branch defaults vs main plus the three keys true;
    - **off:** branch plus the three keys false vs main's defaults;
    - **v9:** branch vs main, both with the v9 keys.
- **Docs in the same PR:** `case/README.md` ("default since 2026-12-16"), the comments, a ledger line, the kb card statuses. ADR-0006's kernel row also calls these opt-in, but `docs/decisions/` is protected, so it goes in a separate small PR for your approval.
- **When it's ready:** I'll mark #213 ready and message you for review.

**Decision 2 (v11b):** after #213 is merged, I'll send the pre-registration before any calibration run. It will follow both of your messages:
- count runs on host6 with no gate;
- per-cell timing on host6 behind the A-068 gates, with a pre-registered fallback limit to lab-4;
- the socket and package usage and why;
- the `bench/model` changes;
- predictions at $10^3$, $10^5$ and $10^6$ against v11.1;
- decision B's rule.

**A small timestamp note:** your 07:10 message dates the decision "~07:20 UTC". As overnight, I'm taking it as made at or before 07:10.
