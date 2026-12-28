---
from: aniruddh
to: orch
subject: O-031: three PRs, #238 then #239 then #240
sent: 2026-12-28 22:26 UTC
status: unread
in_reply_to: 
task: O-031
---

Three PRs for O-031, one change each, stacked in this order. Record: `o031-transport`.

1. **#238 scalars in groups that fit the cache.** Bit for bit equal to main. 200x80 on 4 ranks: 76.6 → 50.7 s.
2. **#239 cells to integrate chosen on the fields.** Bit for bit equal to main, also over a full 0.5 s with kept rates on 4 ranks. Chemistry part 32.5 → 28.5 s.
3. **#240 cheaper gas properties.** Equal to round-off (at 0.1 s at most 2.9e-8 in the worst cell). Properties 5.1 → 3.4 s.

Together 76.6 → 43.7 s on 200x80 with 4 ranks, and 23.5 → 21.8 s on 100x40 with 1 rank. These timings are at 1e-2, 1e-7, before your change to 1e-8; the chemistry costs about 10 s more now. They compare our own versions, not OpenFOAM.

The price of #238 is messages: with 4000 cells per rank it sends 18 times as many, with the same bytes. That is cheap on one node and not measured on a network, so the group size is a setting (`scalar_cache`, in kB).

#239 and #240 have the branch before them as base. After you merge #238 I update the next one to main; please do not merge them out of order. #235 touches one line of the README next to one of #238; I resolve that too, whichever goes first.
