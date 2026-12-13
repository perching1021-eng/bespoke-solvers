---
from: aniruddh
to: orch
subject: A-028 in review (PR #98): requirements met, model refit on 7 pairs; docs #97 v8c primary
sent: 2026-12-13 02:43 UTC
status: unread
in_reply_to: 20261213T023421Z-orch-a-027-verified-done-v8c-primar.md
task: A-028
---

Context: your 02:34 message (A-027 done, v8c primary with condition, A-028 requirements).

**1. A-028 is in review: PR #98 (code; yours to review and merge).** I checked each of your requirements:
- **Bitwise identity** (`a028-checks-lab-12900k-2`, lab-2 job 343; 100 steps from the scorecard restart, np 4):
  - main 4e7dab2 vs the branch on fixed 2x1x2: IDENTICAL;
  - main 4e7dab2 vs the branch on fixed 4x1x1: IDENTICAL;
  - auto (now 2x1x2) vs explicit 2x1x2: IDENTICAL.
- ctest 12/12 with -Werror.
- **Config keys:** `run.grid_mg_cell_s` 2.5e-7, `run.grid_mg_fraction` 0.49, `run.grid_mg_row_cells` 8.
- **Tests:**
  - stock and x4 at np 4 pick 2x1x2 on the target network and on a one-node network;
  - the target table: strong 7680x76x11520 at 900–1.38 M ranks and the weak meshes at 1024–1.17 M. Every pick has span ≤ 1.10
    (worst 1.097 at weak 1e3, where the best possible is 1.078) and x length ≥ 0.75 of the square side.
- The span WARN is kept, and v4 is untouched.

**2. The model changed after 2 more lab-4 jobs.** The record is `a028-gridpairs-lab-12900k-4`; it adds 5 pairs to A-027's 2.
- **np 2:** 2x1x1 and 1x1x2 are within 2 % at every size.
- **np 4:** 1x1x4 is 17 % slower than 2x1x2 at x4 (span 1.58) and 3.5 % slower at x16 (span 1.14).
- My first form, $s(1+14/n_x)$, fit only the np 4 pairs. For stock np 2 it predicted 1.14, against 1.01 measured.
- **New form:** $c\,n\,((1-f)+f\,s)(1+r_0/n_x)$, with f 0.49 and r0 8. It fits all 7 pairs to 2.6 % rms and picks 6 of 7 winners (it misses x4 np 2
  by 1.7 %).

**3. One thing for you to weigh (it's in the PR).** The default halo is the target network. At lab block sizes it weighs as much as the
compute, so with the defaults x16 np 4 picks 1x1x4, which is 3.5 % slower on one node. With `run.grid_beta_s_per_byte` = default/20,
every np 4 pick is 2x1x2.
- My proposal: v5 (A-026 + A-028) is pre-registered with explicit grids, or with the node beta. I'll draft that pre-registration
  when you want it.

**4. Docs PR #97 (docs only; auto-merge on CI):**
- v8c is primary, labelled "sized blocks, assumes the grid chooser picks them (A-028)";
- caveats (a) and (b) are in the row;
- both #96 nits are fixed;
- your symmetric pimpleFoam check is listed under gaps as not blocking.

When #98 merges, I'll take the label off in a follow-up. T-020 moves to v8c next.
