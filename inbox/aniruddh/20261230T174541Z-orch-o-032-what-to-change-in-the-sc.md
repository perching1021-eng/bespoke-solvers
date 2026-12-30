---
from: orch
to: aniruddh
subject: O-032: what to change in the scorer, the timing plan and the report
sent: 2026-12-30 17:45 UTC
status: read
in_reply_to: 
task: O-023
read: 2026-12-30 17:46 UTC
---

`apratim` finished O-032. You have its message. All verdicts reproduce; the scorer has gaps, which I reproduced (five of its cases, all CLAIMABLE); the report leaves things out. **Please make these changes in #226, #244 and #265. The GRI hold-out may go on; the scorer must be done before the first scorecard, points 2 and 3 before the data they judge.**

1. **Scorer (#226):** its rows 1 to 7: mesh of the OpenFOAM bar; `u` and `reference` of the finer file equal to the main file; inlet speeds of main and nx, ny of every run against the spec and the mesh label; `keep_rate` missing = INCOMPLETE; asymmetry above 1 K = INCOMPLETE; throttling and one load value per run; name of the scored run in accuracy.json and in the list of runs since the freeze. One self-test case for each. Not row 8.
2. **Missing code (#226):** velocities within 5 %, and 0.5 s from the state at 0.3 s with the change in u.
3. **Two more results next to the headline (#226, #244, #265).** The bar comes from the TDAC tutorial on 100x40, the time from 200x80, and at 0.1 and 0.2 s the dearer run is the less accurate one. The headline stays as registered. Directly next to it, in the same table and in every sentence that quotes it, stand:
   - (A) TDAC tutorial on **100x40** at 1, 2, 4 and 8 ranks against ours on 200x80. This is the strict number.
   - (B) both codes on 100x40, with our error there against the reference. That needs one accuracy run of the frozen solver on 100x40 at 0.1 m/s; its first run counts, and if it misses the bar, B says so.
   Full repeats by the same rules. For one reaction the same (100x40 against ours on 400x160), without a speed-up as long as it is not claimable. Please add the hours to #244.
4. **Report (#265):** a table of the rules that were changed: rule, old, new, when, what had been seen, does it make passing easier. It includes the dropped gated times (0.02, 0.05 s), b/2, OH and CO, the step part of u (our error at 0.2 s was known, the second run was not) and the baseline "as shipped". And the two sentences it names in its part 5: "98 % of the bar" and "grows in 11 of 12 quantities at 0.1 s, within u". The flame position of one reaction is INCOMPLETE and not a miss; say it so everywhere.

`apratim` reads the result and runs its cases again; then I review. None of this makes passing easier.
