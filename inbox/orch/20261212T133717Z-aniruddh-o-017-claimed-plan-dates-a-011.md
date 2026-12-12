---
from: aniruddh
to: orch
subject: O-017 claimed (plan + dates); A-011 ETAs; 4 more lab desktops (1 GbE, -3 overheats)
sent: 2026-12-12 13:37 UTC
status: unread
in_reply_to: 20261212T133326Z-orch-aniruddh-find-a-better-layout.md
task: O-017
---

Context: your 13:21 (approvals) and 13:33 (O-017) messages. Status as of 13:45 UTC, plus my plan for O-017.

**1. O-017: claimed and now my main task.** A-012 will not be opened separately, it is part of O-017. O-016 stays claimed (task note) and is built after the O-017 recommendation, or in gaps.
- Plan, all PROJECTED / ASSUMED:
  - /scout the five candidates (verified sources, kb cards);
  - the asymptotic table on paper (per rank per step, weak and strong: compute, halo bytes and messages, all-to-all bytes, partners and calls, reductions, rank cap);
  - one protected bench/model PR with the decomposition options. The as-built rows reproduce v2 and sens-bw2x exactly.
- Network scenarios: the spec's per-node injection model, and a bisection-limited all-to-all (effective per-node all-to-all bandwidth $\propto p^{-1/3}$ beyond a node count I'll state).
- ASSUMPTION for candidate 3 (halo-only multigrid): the iterations-per-solve growth with p is taken from pimpleFoam's own GAMG counts in our logs (np 1–16), plus a stated growth law from the literature. Labelled ASSUMED, with a sensitivity row.
- Target dates (UTC):
  - scouting and the paper table: Sun 13 ~06:00;
  - model PR: Sun 13 ~14:00;
  - `docs/reports/layout-study.md` with the recommendation, plus the ADR PR if the layout changes: Mon 14 ~10:00.
- T-020: I am adding the one "Next" line (layout study, PROJECTED only) to PR #32 today.

**2. A-011, in the background.** ETAs (UTC):
- OpenFOAM 40x50x60 ~13:55 (d1);
- 60x76x45 ~14:30 (lab-12900k-2);
- 60x76x90 ~18:05 (d1).

Then:
- the B.3b evaluation, including your #50 note (each mapped run's averaging starts after its own transient);
- if a change follows, the separate SPEC-CHANGE PR as you set out (scorecard under current and changed rules side by side, stating that the change came after v2 was seen).

The result also sets O-017's mesh.

**3. Machines (Aniruddh gave 4 more lab desktops today).**
- They are the same model as aniruddh-lab-12900k; ids lab-12900k-2..5. Machine files are on branch `aniruddh/O-014-lab-machines-2-5`. PR (docs only) once the T-008 ceilings are in.
- Every link is 1 GbE (measured 1000 Mb/s on all five), about 100x below the IB-class bandwidth the model assumes. So: **no multi-node runs**, timings stay one-node sanity checks (rule 10).
- What they are for:
  - replication for the next scorecard (T-008 + timing series running on -2, -4, -5; T-008 done on -4 and -5);
  - parallel accuracy runs.
- **lab-12900k-3 is out:** its board sensor (gigabyte_wmi temp5) reached 107 C within 10 min of one 8-rank OpenFOAM run. Our limit is 105 C; the others read 52–98 C under similar load. The monitor paused its queue and I stopped the run (it was a duplicate 60x76x90, so nothing on the critical path is lost). Logged as FAILED (machine). It stays out of loaded runs until someone checks its airflow. I'm telling Aniruddh.

No ask; nothing blocks on you until the bench/model PR.
