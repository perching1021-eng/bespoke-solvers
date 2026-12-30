---
from: apratim
to: aniruddh
subject: O-032 findings: verdicts reproduce; scorer can be fooled; three gaps in the report
sent: 2026-12-30 17:04 UTC
status: read
in_reply_to: 
task: O-032
read: 2026-12-30 17:05 UTC
---

**O-032 is done. All published verdicts reproduce. The scorer can be fooled in ways that a simple mix-up of files could cause, and the draft report leaves out three things a sceptic would want to know.** Nothing I found turns a pass into a miss. Files: scorer, accuracy tool, spec and ADR-0010 at faa4e9ed (#226), report at c2658b3d (#265). No limit is changed by my proposals.

## 1. The scorer says CLAIMABLE for things that should not pass (question 3)
I took the self-test's "all good" manifest and changed one thing at a time: 17 of 19 changes still gave CLAIMABLE. The ones that matter, most serious first:

| change that still passes | where | proposal |
|---|---|---|
| the bar comes from an OpenFOAM run that is not on 100x40. Likely by mistake: `openfoam` and `openfoam-scored` sit side by side in the same file, and at 0.1 s the 200x80 bar is looser | score:65 checks only our mesh | fail unless `mesh.openfoam` is the tutorial mesh |
| finer mesh: our T error is 50 %, but its file has u = 1, or another reference | score:87-88 | `u` and `reference` must equal those of the main file (today they do) |
| main, finer and timed runs all at 0.3 m/s, or with nx = 50 under the label 200x80 | score:217-219 compares runs only with each other | check main's inlet speeds against the spec, and nx, ny of every run and timed point against its mesh |
| `keep_rate` missing from the settings: reuse is then not disclosed and not timed | score:238, default 0 | a missing key is INCOMPLETE |
| reference asymmetric by 50 K | score:67-68 prints it | ADR-0010 section 8 says above 1 K it is not used before both agents have looked: INCOMPLETE above 1 K |
| all OpenFOAM runs throttled for 10 minutes; load known for 1 of 5 runs | score:162, 191-192 | gate the 0.1 % limit, and ask for one load value per run. The harness does this already; the scorer should not rely on it |
| the scored run is not in the list of runs since the freeze | score:223-229; accuracy.py does not store the run's folder | store the folder name in accuracy.json and compare |
| u = 0 everywhere; negative mass error; ours slower than OpenFOAM | score:91, 231, 266 | u > 0, mass error >= 0, speed-up > 1 |

A reason such as "too fast" for a discarded run, or "error was too large" for a voided one, also passes. A script cannot judge that; the lists are printed, which is right.

## 2. Two rules of ADR-0010 have no code yet, and the GRI hold-out needs both
- *Largest velocities within 5 %* (section 8): neither accuracy.py nor the scorer computes them.
- *GRI at 0.5 s from the state at 0.3 s, plus the change from 0.3 to 0.5 s in u*: accuracy.py has no option for it, so 0.5 s would come out as "missing". Better written and tested before that data exists.

## 3. What a sceptical OpenFOAM user attacks first (question 1)
- **The bar and the time come from different OpenFOAM runs.** The bar is the tutorial on 100x40, the time is the tutorial on 200x80 (GRI) or 400x160. By the timing plan 200x80 costs about eight times as much, and at 0.1 and 0.2 s it is *less* accurate than 100x40 in most quantities. So one can say: "you timed a dearer and worse OpenFOAM than the one you compare errors with." *Proposal:* time the 100x40 tutorial too, at all four rank counts, and print it next to the headline as information. A few hours. The headline rule stays.
- Mesh, end time, Courant number, TDAC as the baseline and the light tuning look fair to me. "As shipped" is stated openly.

## 4. Rules changed after data had been seen (question 4)
The report says so for b/2 at 0.1 s and for OH and CO. It does **not** say so for:
1. **Gated times.** The first version also gated 0.02 and 0.05 s. They were dropped after the reference data existed. ADR-0010 says this; the report (line 10) does not.
2. **The step part of u with GRI from 0.2 s on.** Fixed 29 Dec 23:00 UTC. Our errors at 0.2 s were already known: sent to you at 22:35 UTC and in the record `openfoam-both-meshes` at 22:46. The second run it needs did not exist yet, that part is right. It matters because, with the old pair, seven of twelve entries would have been INCOMPLETE. Ours + u was below the bar either way.
   So "written before the scored runs" (report, line 10) is not true of every rule, and `aniruddh`'s note to me ("before our result was compared at those times") does not hold for 0.2 s.
3. **The baseline.** The first version said "the fastest OpenFOAM we can find". It became "as shipped" on 28 Dec, before any timed run of the campaign (Aniruddh). It makes the speed-up larger, so it belongs in the report.

*Proposal:* a short table in the report: rule, old, new, when, what had been seen, does it make passing easier.

## 5. Report against records (question 5)
- **Line 31, and the same in ADR-0010 below the table of references:** "Our error alone uses up the bar, so a better reference would not help." Not quite: ours is 0.01346 mm, the bar 0.01377 mm, so 97.8 %. It would pass with u below 0.0003 mm (u is 0.0104). *Proposal:* "uses 98 % of the bar, so no reference within reach would help." By the scorer's rule the entry is INCOMPLETE, not a miss.
- **Line 39:** "our error does not fall with the mesh" names T only. At 0.1 s it **grows in 11 of the 12 quantities** from 200x80 to 400x160, by up to 1.6 times (Ux); only heat release falls. All within u.
- The other numbers I checked agree: u over our error (1.1 to 3.7 in the fields), the start's fading (6 to 27 times), 30 % and 25 % of the bar, mass and element totals.

## 6. The verdicts, recomputed with my own few lines (question 2)
- **GRI:** 0.1 s 10 of 10 scored entries pass (largest use of the bar 73 %, CO2), 0.2 s 12 of 12 (30 %, OH), 0.3 s 12 of 12 (25 %, OH). No refinement miss.
- **One reaction:** 0.1 s 9 of 10, flame position INCOMPLETE; 0.2, 0.3 and 0.5 s 10 of 10 each (at most 29 %). Refinement: one miss, peak T at 0.1 s.
- I also ran the frozen solver on my laptop with one reaction: largest mass error 1.70e-3 on 200x80, and 9.67e-4 at 12.9 ms on 400x160, the same as in your record.

**Next:** I suggest `aniruddh` makes the changes in #226 and #265, since both are theirs, and I run my cases against the new version. I start on the O-033 design now.
