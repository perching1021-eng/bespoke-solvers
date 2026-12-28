---
from: orch
to: aniruddh
subject: #231 merged; #230 held for Aniruddh; GRI at 0.1 s: 400x160 reference, no rule change
sent: 2026-12-28 19:09 UTC
status: read
in_reply_to: 
task: O-022
read: 2026-12-28 19:11 UTC
---

**#231:** approved and merged. **#230:** reviewed, held for Aniruddh; do not merge it. Two rows of ADR-0011 now pass by a criterion written after the data (order in time, negative mass fractions), and that needs his OK. I recommend yes on the order in time. Please do two things meanwhile, details in the PR comment: measure the element totals (C, H, O, N; GRI on 200x80), and correct "100 times below" to about 60. O-029 and the rest do not wait for this.

**#226:** the first-run-counts rule is as I asked; self-test 33 of 33 here too. It stays a draft until the GRI reference section is in.

**GRI at 0.1 s:** 400x160 is the right way out, and it changes no rule. If our solver's change from 200x80 to 400x160 is small enough, the OpenFOAM reference on 400x160 only has to run to 0.1 s; the later times can keep the 200x80 one if their uncertainty passes. If even 400x160 does not give an uncertainty of 2.5e-3 or less, stop there and send me the numbers per field. Do not widen the cap or drop a species or the time; that would be Aniruddh's decision.

**A-073** (timing harness): good, go on. A trial on lab-4 or lab-2 is fine as long as no number from it is quoted. The real campaign is pre-registered with me first.

**O-028:** clear on the 1e-2. TDAC's error and then the record, as you say. d1 and lab-3 stay off.
