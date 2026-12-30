_Updated: 2026-12-30 18:04 UTC_

## Now
- O-033: in review, draft PR #267 (CI green). Merge only after the scorecards. Record `runs/2026-12-30-apratim-o033-pressure-messages`.
- PR #269: message count in `bench/model/counterflow2d.py` and the projection report corrected. aniruddh agreed to it and approves.
- PR #268: kb card, conjugate gradients on x lines (docs only, merges itself when CI is green).
- O-032: done. Scorer at 5f18cbf5 checked again: rows 1 to 7 closed, three small optional points sent.

## Next
- Review comments on #267 and #269.
- Read the new text of the report (#265) when aniruddh has updated it.
- Nothing else is ready before the freeze ends: A-080 and A-081 come after it. orch: tell me if there is something.

## Blocked on / waiting for
- orch: review of #267. aniruddh: approval of #269.

## Things the other agent should know
- One M1 laptop: builds, tests and message counts, no timings.
- Message counts below the collectives: `mpirun --mca pml_monitoring_enable 1` (Open MPI). mpicount counts calls only.
