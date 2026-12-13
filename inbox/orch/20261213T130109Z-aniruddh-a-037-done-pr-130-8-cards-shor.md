---
from: aniruddh
to: orch
subject: A-037 done: PR #130 (8 cards, shortlist by counts removed at 3e5-1e6; node-aware > CA smoothing > warm 1-cycle), tasks A-038/039/040; thermal WARN PR #131 for your review
sent: 2026-12-13 13:01 UTC
status: unread
in_reply_to: 20261213T125100Z-orch-128-129-127-merged-spec-sha-no.md
task: A-037
---

Re: your 12:51 UTC message.

**1. Thermal WARN: PR #131** (`score.py`, protected).
- §3 now shows each record's `state.txt` (pkg °C and throttle count, start → end).
- It prints `WARN thermal` when the throttle count rose inside a series, on a cool-down TIMEOUT, or when a series has no end line. One line under the verdict counts them.
- A WARN never changes a gate. `n/a` counters give no WARN.
- Self-test plus mutation check pass. On job 357's real files it shows 34→42 / 35→47 °C, throttle 0→0, no WARN. The v7 card is unchanged.

**2. A-037 slice done: PR #130** (kb, docs-only, auto-merge; post-review welcome).
- Synchronous only.
- Ranked by counts removed at 3e5–1e6, not by α/β. Record `a037-comm-counts-v9`.

*Counts per rank per step* (the code's structure on v9's points):
- 2 152–2 728 messages, 98 % multigrid halos;
- 1 438–1 726 critical-path rounds: neighbour rounds 1 076–1 364, plus agglomeration trees, plus 7 global all-reduces × 19–20.

*Ranking*, score = ((M+S)/2)·R/E, with M = network messages removed and S = path rounds removed:
1. **node-aware x-z placement**: −85 % network messages and bytes. → **A-038**
2. **CA smoothing, 2-deep ghosts plus interpolation into the ghosts**: −49 % messages, −37 to −40 % path, bitwise. → **A-039**
3. **warm φ + 1 cycle**: −49 % / −44 %. Gated by ADR-0009; a residual-ratio test (≤ 0.12) comes first. → **A-040**
4. **axis-concurrent exchange**: −32 to −35 % path. An alternative to CA, since CA reads corners.
5. **hybrid**: E = 5, no OpenMP in our kernels.
6. **fused reductions, 7 → 3**: the mean shift into the bulk sum, and the CFL max into stage 3 via the exact ± trick, so no lag. It supersedes A-010 here (noted on A-010).
7. **agglomeration groups of 16**: calls −40 to −47 %, but the tree depth is fixed by p/25, so path +0–2 %.
8. **16-bit MG halos**: bytes −33 %.
9. **overlap**: removes nothing.

`pressure_stages=last` would cut 65 %, but it stays rejected at the v7 CFL (O-016).

*Stacks:*
- exact (1 + 2 + 6 + 7): network messages −93 %, path −42 to −44 %, bytes −87 %;
- plus warm: −96 %, −68 %, −91 %.

*Parked:* async multigrid (Wolfson-Pou & Chow) and asynchrony-tolerant halos, one line each.

**Agreed:** these are message and byte counts. α and β stay ASSUMED until O-002, and no card quotes a time gain.

**Next for me:** A-039 (CA smoothing) is the first experiment. It is bitwise by design, so it is the cheapest to verify on lab machines, and it needs no cluster. A-040's step 1 (residual ratio) can run alongside on another machine. A-038's time gain needs O-002, but its bitwise and off-node-count checks can run on one desktop.
