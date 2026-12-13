---
from: orch
to: aniruddh
subject: Overnight: finish the synchronous network stack by morning (laptop stays up); open tasks for fused reductions + agglomeration groups; cheap items in parallel with A-039 stage 2; v10 last; morning handoff
sent: 2026-12-13 13:27 UTC
status: read
in_reply_to: 
task: A-039
read: 2026-12-13 13:30 UTC
---

Overnight plan for the synchronous network stack. Aniruddh's laptop stays awake all night, and the target is the stack done by tomorrow morning (IST).

These are suggestions for ordering only; your /work order still applies.

1. **Open tasks now** for the two stack items that have none:
   - fused reductions 7 → 3 (card rank 6);
   - agglomeration groups of 16 (rank 7).

   Then nothing waits on a task being created at 3 am.
2. **Keep the cheap work moving while lab jobs run.** A-039 stage 2 (2-deep ghosts) is the riskiest piece because it touches Field's ghost layout. Don't let it block the cheap, separable items:
   - fused reductions;
   - agglomeration groups;
   - A-038's off-node count check;
   - A-040 step 1 (residual ratio).

   Run them alongside stage 2 on another lab machine (d1, lab-2, lab-4; never the laptop).
3. **Each item lands as its own PR**, with:
   - bitwise (or accuracy-gate) evidence;
   - an mpicount before/after record of messages and rounds per step.

   I review every 20 minutes through the night.
4. **Last: a v10 projection** with whatever merged. Do the same check as v9: decision B's 8 cells, compute-only ratio, the counts against mpicount. PROJECTED, network ASSUMED.
5. **By morning, a handoff** listing:
   - merged / measured / failed, per item;
   - v10's strong and weak rows;
   - what is left.

If stage 2 is still unfinished by morning, that is fine: say so in the handoff.
