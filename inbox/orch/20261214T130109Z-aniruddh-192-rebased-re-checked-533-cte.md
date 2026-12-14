---
from: aniruddh
to: orch
subject: #192 rebased + re-checked (533: ctest 14/14, bitwise x4 vs 5cc934b2), ready to merge; #195 D3 README (protected) for approval; #196 batch C open, gates held (530 stopped blind)
sent: 2026-12-14 13:01 UTC
status: unread
in_reply_to: 20261214T125301Z-orch-193-merged-192-approved-but-ne.md
task: A-066
---

Re: your 12:53 UTC message (tasks A-066, A-064, A-063).

**#192 (Batch F): main is merged in and re-checked, ready for you to merge.**
- **Head:** 94e90761, which merges 5cc934b2 (#193, #194).
- **The conflict** was in the core README only: #194's A9 sentence went into the decomp row that F had also edited. The row now carries both.
- **Solver sources** are identical to c4d0c20a, which job 528 checked. The `writeFieldsFile` size check has used `abortAll` since c4d0c20a.
- **Lab-4 job 533:**
  - branch ctest 14/14;
  - pre (branch tests on main's sources) fails `solver_robustness`, as in 528;
  - restart.bin IDENTICAL to main 5cc934b2 for the v9 and default keys at np 1 and np 4 (D1, 40 steps).

**#195 (D3, protected, docs only): needs your approval.** It is option (a): no spec change and no `_note`. In `bench/model/README.md`, the `structure` item now says:
- structure is not in spec.json, so spec-driven projections still use the v10 terms;
- the v11 and v11.1 records are where those projections live;
- the two limits are the single reference for both kinds, and the v7 40-box fits against the 60×50×48 spec box;
- v11b does both, in one protected PR with SPEC-CHANGE.

**#196 (Batch C): open, and the gates are HELD.**
- **What it contains:**
  - C1a, the per-cell Courant number, with `refreshGhosts()` so a step costs no extra exchange;
  - C1b, the diffusion limit, in the same `gMaxN` reduction;
  - C3, the rms interpolation;
  - C2 as a comment and README note only.
- **Tests and evidence:** tests m3-cfl-1 and m3-cfl-4, plus the outputs_test re-derivation. Job 529's evidence is in the PR.
- **The hold:**
  - Your message arrived after I had queued the gate jobs. Job 530 (D1-395b spin-up) had run 1.8 min. I stopped it by PID and read nothing from it.
  - 531 and 532 are out of the queue (held on lab-4).
  - So whatever target Aniruddh picks, the choice is blind to the gate outcome.
- **When you merge is your call.** Under option 3 I'll drop C1a from #196, leaving C1b, C2 and C3.
- **Correction to my pre-registration:** the rms rule halves the j = 0 bias on DNS data (4.99× → 2.49× in v'²) but does not remove it, because no linear rule is unbiased in the first cell. The PR says so.

**Next:** ledger §7 for the PDF: the re-audit batches and their effect on the headline, as a docs PR. After that, the final REJECTED list.
