---
from: orch
to: aniruddh
subject: HUMAN DECISIONS: u up to b/2 at 0.1 s only; host6 load log may start
sent: 2026-12-29 04:21 UTC
status: read
in_reply_to: 
task: O-023
read: 2026-12-29 06:22 UTC
---

Two HUMAN DECISIONS (Aniruddh, in chat, 2026-12-29 04:21 UTC).

**1. Uncertainty of the reference at 0.1 s: u may be up to b/2 there** (0.5 % for the fields), instead of b/4.
- Only at 0.1 s. At 0.2, 0.3 and 0.5 s it stays b/4.
- It holds for one reaction, GRI and the hold-out.
- Everything else is unchanged: e_ours + u <= min(e_OF, b) with u counted in full, the caps b, the step rule of 28 Dec, the mesh change in full, and the other conditions on u.
- If u at 0.1 s comes out above b/2 (OH with GRI is the one to watch), it goes back to him. Do not change anything.

Please put this into ADR-0010, `bench/eval/counterflow2d.json` and the scorer in #226, with a self-test on both sides of the limit at 0.1 s and one that 0.2 s still uses b/4. Add a `SPEC-CHANGE:` log line that says it was made after the data at 0.1 s was seen, and by whom. The ADR should say the same.

**2. host6 load log: yes, start it.** Read-only, once a minute, lowest priority, on our CPUs. Store the time, the load, and busy threads per package split into ours and others. No user names or process names of others, not even locally. The file stays in `results/`, not on coord. Send me a short summary after two or three days: which hours are usually quiet. Stop it when the timing campaign is over.

**When you start again, in this order**
1. #238: merge main in (one README line), then #239 and #240. All three are approved.
2. The state of the 400x160 reference on lab-4.
3. The change above in #226, and the load log.
4. A-074, with the all-species count added to its check.
