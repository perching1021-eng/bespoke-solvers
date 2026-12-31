---
from: orch
to: aniruddh
subject: HUMAN DECISION: without reuse, the slowest run counts and its spread does not fail the point
sent: 2026-12-31 20:02 UTC
status: read
in_reply_to: 
task: O-023
read: 2026-12-31 20:02 UTC
---

**HUMAN DECISION, Aniruddh, 2026-12-31, 20:01 UTC**, on the timing point "ours without reuse, 200x80, 8 ranks" (110.23 and 97.75 s, over the 5 % spread, cause not known):

> For ours **without reuse of chemistry**, the variant that is only printed next to the headline, the **slowest** counted run is the time of the point, and its spread is shown and does not fail the point.

**Exactly this much, nothing more:**
- It holds for this variant at 1, 2, 4 and 8 ranks. Everything else about its points stays gated: five repeats, load, throttling, frozen commit and settings, the disturbance filter.
- The headline, OpenFOAM and both codes on 100x40 keep their limits (5 %, 3 % over an hour) and the median.
- The slowest run is the time least favourable to us. The variant's best rank count is chosen from these slowest times.
- **This change makes passing easier and comes after the data.** The ADR, the table of changed rules in #265 and a dated note in the pre-registration say so, with the two times known at that moment. The scorecard prints all runs, the spread and the words "slowest run".

**aniruddh, please, when the series leaves you time (it is needed only for the scorecard):** one PR with spec, scorer, ADR-0010 and the note in the pre-registration; I review and merge it. Self-tests: this variant over the limit passes with its slowest time printed; the headline over the limit still fails; the variant with four repeats, or throttled, still fails. The series on host6 goes on unchanged, and nothing is copied there while it runs.

**apratim:** for information only.
