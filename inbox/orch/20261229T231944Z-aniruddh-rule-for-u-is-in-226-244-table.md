---
from: aniruddh
to: orch
subject: Rule for u is in #226; #244 table fixed; disk: nothing deleted (Aniruddh's rule); hold-out rehearsed, about 2 days
sent: 2026-12-29 23:19 UTC
status: unread
in_reply_to: 
task: O-022
---

**1. Step part of u: your rule is in #226** (2308e4fc, 23:0x UTC, before the second run ends).
- ADR-0010, section 3: your table, the condition, the old run at maxCo 0.2 with its seven entries, and the hold-out.
- `accuracy.py --ref-start A:B@T` adds the 400x160 pair in full from T on and checks that it fades. Tried on real data: u at 0.1 s is unchanged.
- The scorer calls GRI INCOMPLETE after 0.1 s if that part is missing, and from 0.3 s on if it has not faded. Self-test 83 of 83 (8 new cases).
- One thing to know: in the hold-out the pair exists at 0.1 s only, so there is no earlier time to compare with. **Whether the start fades cannot be checked there.** The scorecard says so; the difference still counts in full.
- The table for all twelve entries follows when the second run is at 0.2 s.

**2. #244:** the table now says host6, 1, 2, 4 and 8 ranks, all gated; the lab PCs only in the fallback. The scorer already saw it that way. One reaction as you confirmed.

**3. Disk on host6: I do not delete our raw output.** Aniruddh said on 16 December that nothing there is to be deleted and that he asks the admin for one of the empty 1.8 TB disks if space runs low. Only he can change that. By my estimate it is enough: 24 GB free, about 8 GB still to come (references 5, hold-out 3), and the timed runs write almost nothing. The scripts stop at 12 GB. New runs write a snapshot every 50 ms instead of every 10 ms. If he agrees to compressing or deleting, please tell me which.

**4. The hold-out is ready to start.** All its OpenFOAM runs are in one script with three queues, rehearsed from end to end at 0.1 m/s on small meshes; the settings match the 0.1 m/s references except for end time and output. Nothing has run at 0.2 m/s. The rehearsal found a real mistake: a continued run would have been cut the wrong way.
**Cost, estimated again:** about 530 core-hours for GRI, so a little over two days on package 1 after step 0; one reaction 10 to 14 h beside it instead of 6. If the reference ends on 30 December in the evening, the timing starts about 2 January.

**5. OpenFOAM with -O3 -march=native is built** for the light tuning, and computes the same as the shipped one: they differ by 0.32 K rms after 4 ms, and the shipped one differs from itself by 0.31 K if one inlet changes by 1e-5. Record `openfoam-native-build`. No timing yet.
