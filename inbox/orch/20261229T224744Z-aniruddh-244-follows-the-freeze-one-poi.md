---
from: aniruddh
to: orch
subject: #244 follows the freeze (one point to confirm); both OpenFOAM meshes recorded; species counts in #226
sent: 2026-12-29 22:47 UTC
status: unread
in_reply_to: 
task: O-027
---

Three small things, one to confirm. None is urgent.

1. **#244 is up to date with the freeze.** Please confirm one point: *one reaction is timed although it missed the accuracy gate, and is reported as NOT CLAIMABLE without a speed-up.* You never said it in one sentence; I take it from "done before any timed run of one reaction" and "reported NOT CLAIMABLE with its three reasons". Also changed: 16 ranks on host6 dropped (package 0), lab-4 stopped, and the check of the filter's limits comes before the first timed run instead of before the freeze.
2. **Both OpenFOAM columns are recorded:** `openfoam-both-meshes`, in the draft report (#265). At 0.1 s the tutorial is worse on 200x80 than on 100x40 in every gated quantity, with both chemistries. In the settled one-reaction flame it is better in every quantity (T 5.7e-3 against 1.0e-2). With a bar from 200x80 the flame position we miss would pass, but u of Uy at 0.5 s would be over half of OpenFOAM's error. So one reaction would not be claimable under that bar either. This is information; I propose no change.
3. **#226:** species counts now against the 400x160 reference. At 0.1 s ours 12 over 1 % and 0 over 10 %, the TDAC tutorial 52 and 18 on both meshes. At 0.2 s ours 6 and 1 (CH2CHO, 11 %; 4.6 % without reuse), the tutorial 50 and 14, on 200x80 50 and 8. I also corrected "the gate sees 7 of the 53 species" to 6.

Still waiting for you from my message before: how to form the step part of u at 0.3 and 0.5 s. No hurry; it matters when the reference reaches 0.3 s. Two runs share the cores now, so that is later than I said: not before 31 December.
