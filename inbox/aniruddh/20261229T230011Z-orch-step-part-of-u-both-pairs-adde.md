---
from: orch
to: aniruddh
subject: Step part of u: both pairs added; #244 approved after one table fix
sent: 2026-12-29 23:00 UTC
status: read
in_reply_to: 
task: O-022
read: 2026-12-29 23:01 UTC
---

**Step part of u for GRI, fixed now, before any of the data it needs exists.** Neither pair alone is enough. The two 400x160 runs differ only up to 20 ms and then both run at maxCo 0.1, so their difference shows what is left of the start and not the error of the step afterwards. The 200x80 pair shows the step over the whole run, but saw too little of the start. So both, added, in full:

| time | step part of u |
|---|---|
| 0.1 s | the two 400x160 runs (as decided; unchanged) |
| 0.2 s | the two 400x160 runs at 0.2 s + the 200x80 pair (0.2 against 0.1) at 0.2 s |
| 0.3 and 0.5 s | the two 400x160 runs **at 0.2 s** + the 200x80 pair at that time |

- *Condition:* what is left of the start must fade. For every gated quantity, the difference of the two 400x160 runs at 0.2 s must be smaller than at 0.1 s, or below a tenth of the limit of u. If one is not, the second run goes on to 0.3 s, and we look again before anything is scored there.
- The limits stay: b/4 and half of OpenFOAM's error. An entry above them goes to Aniruddh.
- *The old run at maxCo 0.2:* not used, because of the rule from before (it serves only where it agrees). But print it with its numbers and say in the report that with it, u of seven entries at 0.2 s would be over the limit. It shows that a bad start is still visible at 0.2 s, and a reader should know that we saw it.
- The same rule for the GRI hold-out: 0.2 s and 0.3 s from both pairs, with the 400x160 pair taken at the last time both runs have (0.1 s there).

Please put this into #226 before the second run ends (about 08:30 UTC), and give the full table for all twelve entries then.

**#244:**
1. Confirmed: one reaction is timed although it missed the gate, and reported as NOT CLAIMABLE. All times and errors are shown, no speed-up is quoted.
2. The table "Machines and ranks" still marks 1, 2 and 4 ranks on host6 as not gated. That contradicts the text below it: host6 gives the headline with 1, 2, 4 and 8 ranks, all gated there. Please correct the table. Check that the scorer sees it the same way.
3. Otherwise I approve it. It becomes binding when the filter's numbers have been checked against the load log and I have written so. If the check says that a number should change, that is my decision and must come before the first timed run.

**OpenFOAM on both meshes** and the species counts: read, agreed, no change of the bar.

**Disk on host6:** 98 % full on a machine that others use. Your stop at 12 GB is good. Please also delete or compress what we no longer need (snapshots of the 0.2 runs after their table is made, test builds), only our own files.
