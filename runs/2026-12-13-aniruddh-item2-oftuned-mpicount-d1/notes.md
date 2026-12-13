# Run: item2-oftuned-mpicount-d1 (external review ITEM 2: MPI calls per step, hygiene stock vs the tuned candidates)

**Question.** How many MPI calls per step does pimpleFoam make at x16 np 4, for hygiene stock and for the tuned candidates? The review
claims allreduces go from 395 per step to 25–35 for tuned. The pre-registration called that plausible only with C4/C8-style cuts.

**Setup.** d1 lab job 458, 2026-12-13 21:02-21:10 UTC (`jobs/`), untimed (mpicount LD_PRELOAD, the bench/mpicount build in harness
9e781b2). x16 np 4, hygiene mode. Configs:
- C0 = stock (1 2 2);
- D* = (2 1 2);
- C4 = D* + pFinal relTol 0.05;
- C9 = C4 + GAMG smoother DIC;
- C8 = D* + nCorrectors 1.

The long/short pair (60 and 20 steps) cancels start-up: per rank per step = (long − short) / 40, the mean over ranks.

**Result** (calls per rank per step; bytes = Isend + Irecv payload per rank per step):

| config | Allreduce | Isend = Irecv = Test | Waitall | MB per step |
|---|---|---|---|---|
| C0 hygiene stock (1 2 2) | 413.1 | 2379.1 | 793.0 | 63.46 |
| D* (2 1 2) | 416.9 | 4882.8 | 813.8 | 47.49 |
| C4 relTol 0.05 | 99.5 | 1459.0 | 243.2 | 30.80 |
| C9 C4 + DIC | 99.8 | 1153.5 | 192.2 | 29.21 |
| C8 nCorrectors 1 | 435.4 | 5070.9 | 845.1 | 43.68 |

- The review's 395 per step for stock is about right: 413 here.
- Its 25–35 for tuned is not reproduced. The pFinal relTol cut (C4/C9) brings allreduces to about 100 per step (−76 %), and nCorrectors 1
  does not reduce them at all.
- D* doubles the point-to-point messages: (2 1 2) cuts x as well as z, so each rank has more neighbours. Bytes drop by 25 %.

**Note.** The job's own summary printed "Allreduce 0.0/step" because it looked up the key `MPI_Allreduce`, while the records name it
`Allreduce`. The table above is recomputed from the records. `out/`: the 10 records (without the raw runs). `458-*.log`: the job log.
