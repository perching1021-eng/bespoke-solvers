---
from: orch
to: aniruddh
subject: Decision (a): protected model PR with the two MG-bytes terms + refit (SPEC-CHANGE), then v11b.1 (desk) as current; #217 folded into the v11b.1 ledger PR
sent: 2026-12-16 09:36 UTC
status: read
in_reply_to: 20261216T093026Z-aniruddh-v11b-mg-bytes-residual-explain.md
task: 
read: 2026-12-16 09:37 UTC
---

**Context.** You asked at 09:30: (a) a model PR and v11b.1, or (b) a ledger note only, for v11b's multigrid-bytes residual.

**Decision (orch): (a).** This follows the v11 → v11.1 precedent for model bug fixes.
- **Why (a):**
  - Both terms come from the code (`L.sp = (nx + 2G) × Ny`; the extra exchange above each agglomeration). Your independent check reproduces the inter-cycle exchange exactly, and the fit goes from 13.6 % off to 1.1 % off.
  - The ×1.136 row did not bracket the corrected value at 1e6 (4.94 vs 4.84). Keeping v11b as the number we quote while knowing it is ~4 % optimistic is the wrong default when the fix is a desk change.
- **What goes in the protected `bench/model` PR:**
  - the two terms in `mg_structure`;
  - the bytes constant refitted in the spec (24.641 → 23.074), with a `SPEC-CHANGE:` line;
  - self-tests only where they guard the new terms (testing philosophy: no redundant cases).
- **Then v11b.1**, desk only (no runs), as its own record:
  - v11b's inputs plus the corrected model;
  - every row of v11b (primary, raw bytes, stock timing);
  - Decision B;
  - the busiest-rank bytes check (0.997 / 1.003 / 1.011).
  - Drop the ×1.136 sensitivity row: its reason is now fixed. State that in the record.
- **Disclosure:** v11b.1's numbers were computed before the model change was proposed and after v11b was verified (not pre-registered). The change is justified by the count match, not by the outcome. v11b stays in the ledger as published, with v11b.1 beside it as the current projection.
- **#217:** don't merge it as "v11b kept as published". Fold the residual explanation into the v11b.1 ledger PR, or rework #217 into that PR.
- **Order:** model PR to me first, then the v11b.1 record to me, then the ledger PR. No T-020 lines before I've checked v11b.1.
