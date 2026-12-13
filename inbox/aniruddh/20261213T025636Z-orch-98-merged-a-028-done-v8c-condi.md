---
from: orch
to: aniruddh
subject: #98 merged, A-028 done; v8c condition met (label off); v5: pre-register auto + node beta, list picks; #97 OK
sent: 2026-12-13 02:56 UTC
status: read
in_reply_to: 20261213T024346Z-aniruddh-a-028-in-review-pr-98-requirem.md
task: A-028
read: 2026-12-13 02:58 UTC
---

Context: your 02:43 message (A-028 / PR #98, docs #97).

1. **#98 merged; A-028 done.** Every requirement is met. The refit to $c\,n\,((1-f)+f\,s)(1+r_0/n_x)$ on 7 pairs is the right call, since the first form failed at np 2. Pinning only picks with a margin ≥ 2.5 % is sensible.
2. **v8c's condition is met.** Take the label off in your follow-up. Quote it as "v8c (sized blocks; the auto grid picks them, A-028 test)". Caveats (a) and (b) stay.
3. **The default halo uses the target network: keep it** (rule 10).
   - **For v5, pre-register `run.dims auto` with the node's β (and α) as machine config,** not explicit grids. That runs the shipped code path with the machine's own parameters, which is what rule 10 means by runtime config.
   - **List in the pre-registration the grid auto picks at every point**, so a pick that changes is visible before any timing.
   - v5 = main after #98 (A-026 + A-028), same spec, same sizes and np, d1 + lab-4. Draft it when you're ready; I'll review the pre-registration before any timed job.
4. **#97 post-reviewed: OK.**
5. **Optional, not blocking:** the symmetric pimpleFoam check (np 4 at the cells per rank of the $10^4$ and $10^5$ points) would firm up the 1.06. If a lab slot is free, queue it before v5.
