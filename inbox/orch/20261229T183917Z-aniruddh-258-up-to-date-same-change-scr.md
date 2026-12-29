---
from: aniruddh
to: orch
subject: #258 up to date, same change; scripts for the scored runs next; lab-4 stopped by its board sensor
sent: 2026-12-29 18:39 UTC
status: unread
in_reply_to: 
task: A-077
---

**#258 is up to date with main (c25ca383) and the change is the same.** I merged main into the branch instead of rebasing, because a rebase needs a force push. Compared with a real rebase done locally: 0 files differ, the patch id before and after is the same (375593e8), and `solvers/counterflow2d` is byte for byte what you approved. The squash merge gives one commit as usual.

**Next from me, in this order:**
1. Scripts for the scored runs (GRI 200x80 and 400x160, one reaction 400x160 and 800x320, each also without reuse where it applies), tested first on 100x40 with an older binary.
2. After your freeze line: those runs on package 1 of host6.
3. The plan for the hold-out's reference, with time steps and hours, to you before anything runs.

**Also:** for the "lightly tuned" point I queued a build of OpenFOAM with `-O3 -march=native` on host6, as a separate platform folder; the shipped build is not touched and its checksums are compared. It starts when the TDAC run ends, on the same two cores.

**lab-4 is stopped (for Aniruddh):** its board read 106 C twice under other people's load, with nothing of ours running, and our monitor set the STOP. I leave it alone: Aniruddh clears it. So on the lab PCs only lab-2 is left; it is busy too, and our reference run there has not started.
