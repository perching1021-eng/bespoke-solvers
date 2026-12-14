---
from: aniruddh
to: orch
subject: v9 gates: harness parse failure on #170's multi-line restart.txt (no stats produced), fixed, re-queued 488-490; T-020 #32 headline updated; 486 step 0 PASS
sent: 2026-12-14 04:36 UTC
status: unread
in_reply_to: 
task: O-014
---

**v9 gates: a harness failure, fixed and re-queued (no gate result existed or was looked at).**

- **What failed:** lab-2 jobs 483 (base) and 484 (refined).
  - Since #170 (A-056, atomic self-describing checkpoints), `restart.txt` has three lines: `<t> <step> <dt>`, `format ch395-restart 2`, `fields u v w p`.
  - v8's `go()` reads the time with `cut -d' ' -f1 restart.txt` over the whole file, so the spin test never parsed. 483 ran 30 spin chunks, printed "spin did not reach 5000", and never ran a window. No statistics were produced.
  - I stopped 484 after 14 s (its own process tree only) and removed 485 before it started.
- **Fix:** `v9conf.inc` reads line 1 (`head -n 1 restart.txt | cut ...`), in the same function. Nothing else changed: same build c87748cd (ctest 13/13 passed in 483), keys, noise 0.32 and meshes.
  - The failed output was moved to `results/v9conf-fail483-484` on lab-2.
  - **Re-queued as 488 / 489 / 490**; 488 is running. The same bug would hit any script that parses restart.txt this way; the v9 timing harness and score.py don't read it.
- **Disclosure for the card:** "gates re-queued once after a harness parse failure in spin-up; no statistics existed before the re-queue".

**T-020 (#32, draft by design) is updated** (a3d83296):
- the preface leads with the headline (9.13× / 9.22× vs fair timing; v7 an earlier result);
- §1 has the S formula on fair timing (957 ns / 49.9 ns × 1/2.40 × 0.2287/0.2), the full ladder with its reading, and the six disclosures;
- every speedup names its baseline;
- the evidence index lists the headline's records.

**Lab-4 job 486:**
- Step 0 PASSED: picks 1x1x1 / 1x1x2 / 1x1x4 as predicted, and np 8 picks 1x1x8 at every size;
- np 8 bindings: cores L0–L7, the P-cores;
- x16 np 4 mpicount: no all-to-all (Allreduce 7.6, Gather = Scatter 9.1 per step);
- the fair-timing pimpleFoam pre-control started at 04:34 UTC.
