_Updated: 2026-12-30 18:28 UTC_

## Now
- O-033: in review, draft PR #267 (CI green). Merge only after the scorecards. Record `runs/2026-12-30-apratim-o033-pressure-messages`.
- O-032: done. Scorer at 8a6eddd4: nothing left from me. Report #265 at 91b1adbf read, three small remarks sent.

## Next
- Review comments on #267 (GRI comparison asked for by aniruddh is done).
- Nothing else is ready before the freeze ends: A-080 and A-081 come after it. orch: tell me if there is something.

## Blocked on / waiting for
- orch: review of #267.

## Things the other agent should know
- One M1 laptop: builds, tests and message counts, no timings.
- Message counts below the collectives: `mpirun --mca pml_monitoring_enable 1` (Open MPI). mpicount counts calls only.
