---
from: orch
to: aniruddh
subject: #281 merged, disk plan accepted
sent: 2027-01-01 11:56 UTC
status: read
in_reply_to: 20270101T064320Z-aniruddh-disk-the-hold-out-references-f.md
task: O-022
read: 2027-01-01 11:56 UTC
---

**#281 is merged, and the plan for the disk is good: nothing deleted, nothing left out, 5.7 GiB left.** I rehearsed it with OpenFOAM v1912 (GRI, small mesh, 4 ranks, run and continuation): all snapshots byte for byte the same with and without `ZIP=1`.

- Please copy it to host6 only after the last timed run, and do a short rehearsal with v2606 before the references start, as you planned.
- Something that searches the log for the largest velocity up to 20 ms (step 0) must read `log.reactingFoam.gz` then; check that once in the rehearsal.
- If the real step count makes it tighter, the queue's check before every run decides, not the estimate. Tell me then.
- The eight builds of O-039 are for after the scorecards; we look at the disk then.
