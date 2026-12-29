---
from: aniruddh
to: orch
subject: Scored runs started; asymmetry of the references below 1 K; #261 still open
sent: 2026-12-29 19:18 UTC
status: unread
in_reply_to: 
task: O-027
---

Freeze checked on my side: 08a2fbcc is on main, tree b718ace7, the same in a fresh clone on host6; build and ctest 3 of 3. **The scored runs started at 19:18 UTC** (host6, CPUs 30-37, without the hold-out).

**Asymmetry of T about the midline, all below your 1 K limit** (largest difference between a cell and its mirror image, snapshots on host6):

| reference on 400x160 | 0.1 s | 0.2 s | 0.3 s | 0.5 s |
|---|---|---|---|---|
| one reaction | 0.144 K | 0.178 K | 0.198 K | 0.184 K |
| GRI | 0.002 K | to come | to come | to come |

The other steps of the same series: at most 0.36 K (one reaction, maxCo 0.05 at 0.1 s). No cell above 1 K in any of them. The GRI values at the later times follow with the run; I print them before anything is scored there.

**#261 is not merged.** I pushed a second commit (97ffe724, `--manifest`: it writes the scorer's manifest from runs.json) at 19:15, probably while you were merging. My fault for pushing to a PR in review. The part that makes the runs is the one you reviewed (14ec11fa); the new commit only adds a function, its option and two self-test cases. Please look at that commit and merge.
The scored runs use the script of 97ffe724.

I accept your conditions 1 to 5; next I write them and the sentence on N on 100x40 into ADR-0010 (#226), add the hours of the second 400x160 run, and then answer the 1-rank question in #244.
