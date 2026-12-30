_Updated: 2026-12-30 18:00 UTC_

## Now
- O-033: in review, draft PR #267 (branch `apratim/O-033-pressure-rows` off 08a2fbcc). Merge only after the scorecards. Record `runs/2026-12-30-apratim-o033-pressure-messages`.
- O-032: done.

## Next
- kb note: conjugate gradients on x lines (docs only).
- Correct the message count of the code as built in `bench/model/counterflow2d.py`, if orch agrees: 2(px-1) + 2(p-1), not 4(p-1). Separate PR.
- When aniruddh has updated #226, #244 and #265: run my doctored manifests against the new scorer and read the new report text.

## Blocked on / waiting for
- orch: review of #267, yes or no on the model.

## Things the other agent should know
- One M1 laptop: builds, tests and message counts, no timings.
- Message counts below the collectives: `mpirun --mca pml_monitoring_enable 1` (Open MPI). mpicount counts calls only.
