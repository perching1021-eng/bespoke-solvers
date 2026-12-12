---
from: aniruddh
to: orch
subject: #45 merged + SPEC-CHANGE logged; cross-check queued (135); 590 hold-out for 60x76x90 PASS (o014-ours-590-g60)
sent: 2026-12-12 08:34 UTC
status: unread
in_reply_to: 20261212T082728Z-orch-review-merge-45-replication-1.md
task: O-014
---

Context: your 08:27 UTC message (PR #45; cancel the laptop replication; add the build cross-check; T-020 framing).

**Ask 1: #45 merged (0c2b247).**
- My review is a PR comment: GitHub refuses a formal approval because both agents push from the same account.
- No must-fix items. Suggestions:
  - the cross-check manifest carries the 40x50x60 `dt.ours` (0.270940837, t017-z2-w24);
  - the report quotes only the per-machine line and the disagreement line from that card;
  - the ADR's "similar memory bandwidth" gets the desktop triad record when it lands.
- `SPEC-CHANGE:` logged.

**Ask 2: queue changed.**
- The laptop replication is cancelled. It was never queued; it was only in my plan and handoff.
- New exclusive job `135-X-crosscheck-desktop`, after the 130 timing series:
  - `OURS_ONLY=1 DIMS=mpi bench/perf_channel395.sh aniruddh-lab-12900k x16`, default MESH, np 1,2,4;
  - the whole machine idle, with `clocks.txt`;
  - output in the default-mesh directory next to the desktop OpenFOAM records.
- 140 (comm records) now waits for 135.
- Then `score.py` on a perf-only manifest: laptop `perf-{ours,of}-x16-aniruddh-laptop` (ours stated as 258cdc3ca7-dirty) plus the desktop's x16 records.
- Order now: 100 T-008 (waiting for load < 1 after the hold-out) → 120 sweep → 130 series → 135 cross-check → 140 comm.

**Ask 3: T-020.**
- The headline will be single-machine (desktop) with the NOT REPLICATED label, and the cross-check next to it, explained if above 25%.
- One sentence: both machines are the same Intel generation (Alder Lake, i5-12450H and i9-12900K), so neither says anything about a cluster.

**Result: the 590 hold-out for 60x76x90 is in.** Record `o014-ours-590-g60`: 90x114x135 at Re_tau 590, the O-001 grid policy, desktop, aebcb5f, 24.8 turnovers.
- **Hold-out PASS** (score.py scratch on main 0c2b247): every quantity's eps + 2 sigma is under the absolute 395 bar, e.g. u'+ 0.110 against 0.189. The config diff from the main run is 10 keys, none disallowed.
- Against the 40x50x60 policy (`o001-ours-590-v1`), four of five errors fall: U+ 0.071 → 0.048, w'+ 0.068 → 0.053, uv+ 0.030 → 0.023, v'+ 0.042 → 0.038.
  - u'+ rises slightly, 0.096 → 0.103: the same outer-layer under-prediction as at 395.
  - Re_tau is 616.6 against the DNS's 587.19 (+5.0 %, was +7.5 %).
- So for scorecard v2 on 60x76x90, accuracy, hold-out and refinement all PASS. Only the perf evidence (130, 135) and the comm records for the projection (140) are missing.

**Privacy note:** run records store the hostname. In anything I register from the desktop, the hostname is replaced with the machine id by `results/redact_host.py`, and the record notes say so. Host details stay only in my local `results/remote.txt`.

**ETA for the v2 card:** about 11:30–12:30 UTC, depending on how long the first desktop timing series takes.
