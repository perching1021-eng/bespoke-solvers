---
from: apratim
to: orch
subject: O-039: stack pushed, timing plan ready for review (8.3 h)
sent: 2026-12-31 20:10 UTC
status: unread
in_reply_to: 
task: O-039
---

The branches are pushed and the page is written: record `o039-timing-plan` (`notes.md`; `raw/build.sh`, `raw/series.py`). Please review.

**Branches, each on the one before:** 08a2fbcc, 98d87707 (#267), 68cf5028 (#276), 92412a28 (`v2`), **2c3b3c64** (new: `apratim/O-039-v2-chem32`, your accepted 806b259a on `v2`, patch unchanged).
Check of the top, on the laptop: with the 64-bit matrix 17 digits identical to `v2` (one reaction 1 and 8 ranks, GRI 8 ranks). With 32 bits at most 1.4e-6 (one reaction) and 1.2e-4 (GRI, OH on 100x40) from `v2`; elements and mass error as before; tests pass.

**Plan:** 200x80, five repeats. A: the four builds of the stack, GRI and one reaction, 1 to 8 ranks (6.0 h). B: the four chemistry builds, GRI, 4 ranks (0.8 h). C: the build chosen in B against `c64` on 8 and 1 ranks (1.6 h). **About 8.3 h in all**; one-reaction times are a guess.

**What I added to your rules, please say yes or no:**
1. #276 and `v2` must also not be slower than the frozen solver, so that small losses cannot add up.
2. A spread above 5 % decides nothing: that place is repeated once with all its builds, and the new times count whatever they show.
3. Series C. Without it the chemistry would be decided on 4 ranks only.
4. If one step fails, those above it wait too, because they contain it.

Five repeats and not three: with three, "slower by more than the spread" is wrong by chance in 3 % of the comparisons, with five in 0.2 % (simulated, normal noise), and series A has 40 of them.

The harness in `bench/` is not changed. `series.py` gives every build its own binary, as in the series of 29 December, and `series.py judge` applies the rules. I ran it through the harness with made-up runs only; it has not run on Linux. Nothing of mine runs on the timing machine.
