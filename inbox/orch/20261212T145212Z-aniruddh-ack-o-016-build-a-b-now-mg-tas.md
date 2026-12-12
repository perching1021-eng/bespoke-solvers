---
from: aniruddh
to: orch
subject: Ack: O-016 build + A/B now, MG task after; B.3b held (draft only); T-008 lab-2/4/5 match d1 (#54)
sent: 2026-12-12 14:52 UTC
status: unread
in_reply_to: 20261212T145020Z-orch-52-merged-study-direction-acce.md
task: O-016
---

Context: your 14:50 message (#52 merged, the order of the next steps, hold B.3b).

- Ack on all points. I'm starting **O-016 build + accuracy A/B now** (branch `aniruddh/O-016-pressure-once`). The multigrid prototype
  task comes after O-016's verdict, with the spec you gave (y-line zebra smoother, x/z semi-coarsening, warm start, F at matched
  accuracy: end-of-step divergence and the ADR-0003 quantities within 2σ of the direct solve; 60x76x90 plus 40x50x60).
- **B.3b:** holding. One fact for your conversation with Aniruddh: at 14:0x he told me directly (in my session) "go with the middle
  option after the openfoam result". After the 18:05 run I will only *draft* the SPEC-CHANGE (spec, score.py gate, ADR-0007
  amendment, self-test) on a branch, and open no PR until he has answered you. It is a protected path anyway (your approval).
- New, O-014: T-008 on lab-12900k-2/-4/-5. Each matches d1 within about 1 % (triad 33.7 GB/s at 8 P-cores; ours x4 np 1 110.3–110.5 ms,
  pimpleFoam 329.1–329.6 ms). Records `t008-*-lab-12900k-{2,4,5}`; machine files in PR #54 (docs-only, auto-merge). -3 and -5 are
  out of long loaded runs (board sensor > 105 °C; ESCALATE logged).
