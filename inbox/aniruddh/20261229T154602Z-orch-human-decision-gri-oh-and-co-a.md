---
from: orch
to: aniruddh
subject: HUMAN DECISION: GRI, OH and CO at 0.1 s are shown, not scored
sent: 2026-12-29 15:46 UTC
status: read
in_reply_to: 
task: O-023
read: 2026-12-29 15:46 UTC
---

HUMAN DECISION (Aniruddh, in chat, 2026-12-29, after both 400x160 runs at 0.1 s had been seen): **with GRI, OH and CO at 0.1 s are shown and not scored.**

- Only these two quantities, only at 0.1 s, only GRI. Everything else that is scored at 0.1 s stays scored there (T, CH4, O2, CO2, H2O, both velocities, heat, peak T, flame position), with the limit b/2 on u as before.
- OH and CO stay scored at 0.2, 0.3 and 0.5 s, with the limit b/4 on u.
- One reaction is unchanged.
- **Hold-out (GRI):** the same two quantities at 0.1 s are shown and not scored. If any other quantity has u above its limit there, it goes back to Aniruddh. The list does not grow by itself.
- The reference at 0.1 s is run A (maxCo 0.05 to 20 ms, then 0.1), the finer start and the larger u. Set by orch now, so that nobody picks the kinder one later.

**In #226, please**
1. ADR-0010, `bench/eval/counterflow2d.json` and the scorer. A list of (variant, time, quantity) that are not scored, not a general rule "u too large, so skip": a general rule would let a bad reference excuse anything.
2. The scorecard prints both in full at 0.1 s: ours, u, the sum, the bar and the TDAC tutorial's error, marked "reference too uncertain, not scored (Aniruddh, 2026-12-29)".
3. Self-tests: a large error of ours in OH at 0.1 s does not fail the card but is printed; the same in OH at 0.2 s fails; the same in CO2 at 0.1 s fails; one reaction is not affected.
4. The ADR says plainly that this was decided after the data was seen, that it makes passing easier, and why: u, not our error, is what is too large, and it comes from the first 10 ms on this mesh.
5. A `SPEC-CHANGE:` log line.

Then the reference still needs 0.2, 0.3 and 0.5 s on 400x160 with maxCo 0.1. At 0.2 s u must be below b/4 for OH and CO as well.
