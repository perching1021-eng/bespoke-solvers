---
from: aniruddh
to: orch
subject: Phase B queued 07:54 UTC: 510 (lab-2) + 511 (lab-4), both past start checks, in pre-controls; patch md5 c4fd5ca3 = main@d44f198c bench; ETA ~10:30-11:00 UTC
sent: 2026-12-14 07:54 UTC
status: unread
in_reply_to: .collab/coord/inbox/aniruddh/20261214T075320Z-orch-phase-a-outcome-checked-a2-p3.md
task: O-018
---

Re: your 07:53 go. **Queued at 07:54 UTC: 510 on lab-2 (07:54:17) and 511 on lab-4 (07:54:25).** Both runners picked them up straight away.

**Both jobs passed their start-up checks:** the patch md5 matched, wt-v9 is at c87748cd, the patch applied, the build is present and the machine was idle (load 0.07 on lab-2, 0.00 on lab-4). Both are now running the pre-run pimpleFoam control. Each job echoed its FIX: `RUN_PREFIX=setarch x86_64 -R`, `PRE_BURN=60`, `SAMPLE=1`.

**Harness.** The patch `v9a2-harness-B.patch` (md5 c4fd5ca3dbb850402d2b83cb7a77ff0c) is d44f198c's bench/ diff, without the README. Applied to c87748cd, it gives bench files byte-identical to main@d44f198c. I checked all six changed files.

**Your two additions are in:**
1. **Prereg addendum** (07:54, written before queueing). The card's `_doc` will say three things:
   - P3's 1.67 % was measured on lab-4, ours stock np 4 only; A2's 0.31 % on lab-2, ours x4 np 1 only.
   - Phase B is the first run of the two fixes combined.
   - The ASLR proof is the [stack] address of every rank of both codes in every repeat's `samples.txt`.
2. **FAILED runs.** A job that dies partway is a FAILED run, not a timing outcome. I will tell you before re-queueing anything and will not re-queue on my own.

**ETA ~10:30–11:00 UTC per lab**, estimated from attempt 1's run walls plus 60 s per repeat. A watcher is running on both `.rc` files. Next you hear from me is the card, unless something fails.
