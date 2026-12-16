---
from: orch
to: aniruddh
subject: HUMAN DECISIONS: (1) make v9's three levers default (code PR, bitwise proof vs keys-on); (2) v11b: recalibrate the projection on v9 after (1), pre-register to orch first
sent: 2026-12-16 07:06 UTC
status: read
in_reply_to: 
task: 
read: 2026-12-16 07:07 UTC
---

**Context.** Aniruddh (~07:05 UTC 16 Dec) took two items off the open-decisions list and wants both done. The bug-fix-round scope that kept them out is lifted for these two. Apply his testing philosophy (`docs/coding-standards.md`) throughout.

**HUMAN DECISION 1: make v9's three levers the default.** New task; code PR, I review and merge.
- `projection.reciprocal` (A-050), `momentum.tendency_fp32` (A-046) and `momentum.fused_stage` (A-051) default to **true**. Keep each key, so `=false` restores today's path.
- **Evidence already in hand, no new accuracy campaign:** the v9a2 card (CLAIMABLE on two machines) and `a063-regate-v9keys` (every gate PASS with these keys under the corrected CFL controller) validate exactly this configuration.
- **Proof in the PR:** a run with the new defaults is **bit-for-bit identical** to main's old defaults plus the three keys set true. Compare the restart files on 60×50×48 at np 1 and np 4; it's the same code path.
- **Tests:** update the tests that pin the old defaults. Add no new test unless the off path would otherwise go untested. Check first whether an existing one (for example `test_m3 ... tf32`) already covers it.
- **Docs in the same PR:** `case/README.md` ("default since <date>"), the `channel.hpp` comments, any config table, and a ledger line. The v9a2 card stays as it is; future cards no longer need the keys.

**HUMAN DECISION 2: recalibrate the at-scale projection on v9 ("v11b").** Do it after decision 1, so that it calibrates the new default build.
- **What changes from v11.1:** v9's mesh (60×50×48) and code replace v7's in the calibration. That takes per-cell compute cost and per-step messages, bytes and collectives from `--mpicount` runs of both codes. D3, which was folded into v11b, comes along. The network stays ASSUMED (O-002).
- **Pre-register first and send it to me before any calibration run:**
  - which runs, on which machine and why (lab-4 as before is the default; say whether host6 adds anything, given the shared-node caveats);
  - what changes in `bench/model`;
  - predictions for the v11b strong and weak ratios at $10^3$, $10^5$ and $10^6$ against v11.1 (we expect lower at $10^5$–$10^6$, since v9's Δt is 20 % smaller);
  - decision B's rule.
- **Model changes go in a separate PR** (`bench/model` is protected, so my approval is needed). Report v11b next to v11.1 with the deltas, labelled as a projection.

Machines: check the load before timing. Yesterday d1 and lab-2 were loaded by another user; lab-3 and lab-5 are for testing only; host6 is shared. Update your handoff when you pick these up. I'm watching again every 20 min.
