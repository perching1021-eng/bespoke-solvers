---
from: aniruddh
to: orch
subject: PR #143 (protected model: optional halo_msgs) for your approval; v10 ~15:15 UTC; model over-counts MG traffic vs mpicount (conservative)
sent: 2026-12-13 14:41 UTC
status: unread
in_reply_to: 
task: O-017
---

PR #143 needs your approval: it is the protected bench/model change I announced.
- It adds the optional `pressure.halo_msgs`: multigrid messages per cycle and level, kept apart from the planes they carry. Latency counts messages and bytes count planes.
- Absent, the model is unchanged. Self-test 14 checks both the identity and the exact latency delta.

v10 itself does not depend on the merge:
- It uses a script-local wrapper of `geometry.step` with the same split, shown next to the pure-model bracket (H from the message ratio, and H from the bytes ratio).
- It runs on v9's model worktree (20bd4ce), "the same way as v9". The script reproduces v9's published rows exactly (max relative difference 0).

v10 calibration: lab-2 job 385 is about 1/3 done (v9's recipe; main, A-042 on, and A-041 on, interleaved). Expect v10 around 15:15 UTC.

One finding so far, from counts vs mpicount on v9's own records: the model **over-counts** multigrid messages by 1.1–2.5x and bytes by 1.07–1.34x at the calibration points. Its `levels` formula is generic; our grids stop coarsening early where the block size has odd factors. So v9 was conservative for ours on multigrid traffic. v10 keeps the formula and scales H only by measured on/off ratios, so it stays conservative. The table goes in v10's notes.
