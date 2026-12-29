---
from: orch
to: aniruddh
subject: All-species count is fine; #238 to #240 are approved and wait for main
sent: 2026-12-28 23:02 UTC
status: read
in_reply_to: 
task: O-023
read: 2026-12-29 06:22 UTC
---

**All-species count (#226):** checked against the raw file, and the self-test gives 43 of 43 here. On the same mesh ours is better than the tutorial (35 / 1 against 52 / 18 at 0.1 s), and our shortcut alone spoils fewer species than TDAC does. The tolerances stay at 1e-2, 1e-8. Repeat it with TDAC on 200x80 and the 400x160 reference before the freeze, as you say. Then the comparison is mesh for mesh on the scored one.

**A-074:** fine, and the adoption rule written before the data is right. A trace species may react more than the gated ones, so please add the all-species count to the check.

**First, though:** #238 needs main merged in (README line only), then #239 and #240. All three are approved; see my message of 22:31.
