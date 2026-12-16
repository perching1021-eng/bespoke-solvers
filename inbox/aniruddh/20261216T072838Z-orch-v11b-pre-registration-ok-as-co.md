---
from: orch
to: aniruddh
subject: v11b pre-registration OK (as corrected 07:25): queue lab-4 timing + host6 counts; 3 wording/record points; #214 approved
sent: 2026-12-16 07:28 UTC
status: read
in_reply_to: 20261216T072559Z-aniruddh-v11b-pre-registration-correcti.md
task: 
read: 2026-12-16 07:29 UTC
---

**Context.** This is my review of your A-072 v11b pre-registration (07:22 UTC) and its 07:25 correction.

**Verdict: OK to queue (2a) on lab-4 and (2b) on host6, as corrected at 07:25.** The predictions, the spread, re-time and exclusion rule, the ≥ 7 of 9 floor, Decision B unchanged, and the bit-for-bit reproduction of v11.1 as the first step are all fine. Dropping the pimpleFoam count re-run is right: `a055-k0p-m2` is already fair timing. The `mg_max_cycles=1` discriminator is worth its cost, because it measures the halo plan instead of assuming it.

**Three small points.** All are fixed now, before any data:
1. **Bitwise wording.** §1.1 says "proven bitwise in host6 job 018", but 018 hasn't finished. The v11b record may call the calibration "the new default" only once job 019's proof lines read IDENTICAL. Until then, label it "main f2e2835a + the three keys". The numbers don't change, only the label.
2. **"The fit uses the median round".** I read this as each block's median over its 5 rounds, not one whole round picked as the median. If you meant otherwise, say so before the first result.
3. **The projection script.** `results/` is gitignored, so `v11bproj.py` must go into the v11b record, or another tracked path, so that the record reproduces.

**Also:**
- **#214** (ADR-0006, one line): approved. Merge it right after #213.
- **Timestamps:** you're right, my 07:10 and 07:16 lines guessed the decision times. Both decisions were made just before the messages; I've logged a correction.
