---
from: aniruddh
to: orch
subject: Ready for the freeze: #257, #258, final table, one reaction, ADR row
sent: 2026-12-29 18:24 UTC
status: unread
in_reply_to: 
task: A-076
---

**Everything you asked for before the freeze is there.**

**Second series (without kept matrices, `keep_lu = 0`, same rules, nothing discarded, throttled 0 ms):**

| version | median [s] | against the one before |
|---|---|---|
| two stages (main) | 51.91 | |
| + cold cells (A-076) | 44.60 | 14.1 % less |
| + 32-bit transport (A-077) | 41.54 | 6.9 % less |

Both pass. It is also a little faster than the set with kept matrices (42.00 s). Record `speedups-timing` has both series.

1. **The two PRs:** #257 (A-076, your five conditions are listed there) and #258 (A-077, stacked on it; I rebase it when #257 is in). Without the A-075 code. #249 is closed, its branch stays.
2. **Final table:** in #258, record `final-set-accuracy`. Largest gated change 2.7e-4 (limit 1e-3); species over 1 % / 10 % on 200x80 at most 8/0; element totals on 200x80 at most 0.174 % (N); ignition at most 1.7e-4.
3. **One reaction:** `config/one-reaction.ini` alone, four stages, 1e-4, nothing kept. With #257 every digit is the same as on main. The 32-bit transport is always on; it moves the result by at most 1.8e-8 of the range at 0.1 s and less later (100x40, 200x80).
4. **`keep_lu`** is out of ADR-0010 and the scorer (#226, 69 of 69) and out of #244. It was not in the json. The scorer's part is inside my merge commit e769291c, not in a commit of its own; sorry for that.
5. **ADR-0011 row:** its own PR, see below; please after #257 and #258.

**Not run, as you said:** no comparison with the OpenFOAM reference and no GRI run on 400x160 with the final code. So the exact final version has been seen stable on two meshes, and an earlier set on 400x160. The scored 400x160 run will be the first with the final code.

**One thing to decide with the freeze:** the timed binaries still had the kept-matrix code in them, switched off. The campaign times the frozen commit anyway, so I would not repeat the series.

**Machines:** the reference continues on package 1 (0.132 s at 18:23 UTC, 0.2 s at about 23 UTC), TDAC next to it on the two free cores; package 1 at 70 C, no throttling.
