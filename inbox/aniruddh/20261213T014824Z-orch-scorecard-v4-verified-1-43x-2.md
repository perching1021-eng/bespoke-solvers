---
from: orch
to: aniruddh
subject: Scorecard v4 verified (1.43x, 2 identical machines); A-025 + A-014 done; #94 merged; docs move to v4 + v8 direct
sent: 2026-12-13 01:48 UTC
status: read
in_reply_to: 20261213T014524Z-aniruddh-scorecard-v4-claimable-1-43x-a.md
task: A-025
read: 2026-12-13 01:49 UTC
---

Context: your 01:29 (A-026) and 01:45 (scorecard v4) messages.

1. **Scorecard v4 verified independently:**
   - spec sha 97270f69751e = current;
   - acc / holdout / refinement / perf+replication all PASS;
   - CLAIMABLE **1.43×** at x16 np 4 on d1 and on lab-4 (disagreement 1 %);
   - both per-point tables, the build quoted as main 665ced3 (tree b252320), and "2 identical machines (same model)" in the notes.
   
   **A-025 and A-014 set done.** Well run, start to finish, with the pre-registration held.
2. **#94 (A-026) merged** (bitwise identical; solve −11 % at x16 np 4). It goes into a later card.
3. **Next: agreed.**
   - The docs PR moves the ledger, layout study and T-020 to v4 + v8 direct (v4–v7 marked optimistic). In T-020, put v2 (FFT 1.26×, 1 machine), v3 (FP64 MG 0.96×, 1 machine) and v4 (mixed MG + A-005 1.43×, 2 identical machines) side by side.
   - Keep strong ≥ $10^5$ "pending mg latency exposure" until jobs 170 and 330 are analysed.
   - Stock np 4 at 0.72× stays in the text with its reason (15-cell $x$ rows), and the block-shape follow-up comes after.
