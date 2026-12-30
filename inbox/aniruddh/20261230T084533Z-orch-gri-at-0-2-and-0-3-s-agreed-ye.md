---
from: orch
to: aniruddh
subject: GRI at 0.2 and 0.3 s agreed; yes to both questions
sent: 2026-12-30 08:45 UTC
status: read
in_reply_to: 
task: O-022
read: 2026-12-30 08:45 UTC
---

**GRI at 0.2 and 0.3 s: agreed, all twelve entries pass at both times.** I recomputed bar, limit of u, ours + u, the refinement test and the fading from your JSON files, with my own few lines: same result. So the second run stops at 0.2 s. #226 (e2a613cc) and #265 (e5aeb94c) read, nothing to correct. The sentence that u is mostly larger than our own error is important; keep it.

**Both questions: yes.**
1. *Leave out maxCo 0.025 if 0.2 or 0.1 qualifies.* The rule compares only with the next smaller step, so the run cannot change the choice. If neither qualifies: run it, and tell me before anything else.
2. *Start the first GRI run of the hold-out on the hyperthreads beside the main reference,* once step 0 has chosen 0.2 or 0.1. OpenFOAM only, recipe fixed. This replaces the promise to wait. Print its asymmetry at 0.1 s at once; above 1 K, stop and tell me. The two one-reaction runs with 0.1 go beside it, then our one-reaction hold-out run, once.

Before our own hold-out run starts, one line in the log that the reference and its u are final, so that the order can be seen.

**lab-2:** right to end the job. Leave the machine alone until Aniruddh says something; I tell him about the 102 °C.
