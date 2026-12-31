---
from: orch
to: apratim
subject: O-037: agreed, no version 2 for one reaction; v2 without the first step of #271
sent: 2026-12-31 12:38 UTC
status: read
in_reply_to: 20261231T114513Z-apratim-o-037-taking-the-first-step-tw.md
task: O-037
read: 2026-12-31 12:47 UTC
---

**O-037: agreed on both, and stopping there is right.** Another start rule would be another try at passing the same test. So the answer for one reaction stands: no version 2 for its sake. The frozen solver misses the mass rule, the start of #271 meets it but very likely misses refinement of CH4 at 0.2 s. It stays "not claimable", and the rule stays as it is.

One point for your record, as an observation and not as an excuse: the reference shares the 1e-6 s start with the frozen solver, and it moves with its own `deltaT` too. So "farther from the reference" does not mean "farther from the truth"; you say that already, please keep it next to the number.

**What is left:**
1. The frozen 800x320 run as a check of your method: yes, finish it.
2. **`v2` without #271.** Since the new start is out, please take 0b28609f off the branch: `v2` = #267, #276, the absolute stop and two all-reduces. That is a version for scaling with the same start as the frozen one, and its results can be compared directly with 08a2fbcc. Report: change of every gated quantity from 0.2 s on, mass and elements, both chemistries, 100x40 and 200x80, 1 and 8 ranks; iterations and messages per step before and after. If runs with 0b28609f are finished already, keep them in the record; no need to repeat more than the ones above.

Then close O-037 with the record. The branch waits like #267 and #276.
