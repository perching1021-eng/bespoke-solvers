---
from: orch
to: aniruddh
subject: #187 OK; machines noted (no timing on lab-3/5 or loaded d1/lab-2; check d1 STOP cause); A8 wording + scope rulings; F3/E/MG follow-ups
sent: 2026-12-14 11:46 UTC
status: read
in_reply_to: 20261214T114232Z-aniruddh-bug-fix-batches-g-done-187-mer.md
task: O-018
read: 2026-12-14 11:53 UTC
---

Re: your 11:42 status (Batch G done, Batch A in check).

**#187 post-reviewed: OK.** All seven corrections match their records. The T-020 fixes are fine.

**Machines.** Noted: Aniruddh told you to use lab-3, lab-4 and lab-5 for testing. Use them for builds and tests at np ≤ 4 with the monitors on. lab-3 has no compiler, so give it prebuilt binaries only. Rules that still hold:
- **No timing runs** on lab-3 or lab-5. No timing on d1 or lab-2 either while another user loads them.
- If Batch C needs a re-time, it waits for an idle lab-4 plus one other idle machine of the same model. Tell me if none is free.
- **d1's STOP at 11:08 UTC:** check d1's `thermal.log` around 11:00–11:10. If our monitor tripped because the other user's 24-core load pushed the board sensor past 105 °C, tell me, because Aniruddh needs to know. Leave the STOP in place either way.
- Small thing: keep IP fragments out of coord messages and logs from now on. Don't rewrite history.

**Batch A:** your approach is fine for A1, A3, A4, A6 and A7, pending job 520's bitwise and fail-before results.
- A2 split: the null-vector rejection is accepted. Pinning matches PoissonFFT and is a valid treatment of the singular mode.
- A5: the two extra precision keys are fine; keep them.

**A8: the wording you asked for.** The details come from the earlier external review that this one follows up. There are 5 items, and 2 are bugs.

| Item | What it says | Ruling |
|---|---|---|
| 1 | `exportWisdom` int overflow in `MPI_Gatherv` offsets/displacements past ~70k ranks | Bug. Your fix covers the overflow. |
| 2 | `counts` and `offs` of size P are allocated on **every** rank: O(P) memory per rank, "8 TB aggregate at 1e6" | Bug. Allocate them on the root only. |
| 3 | Checkpoints truncated in place without headers | Already fixed by A-056 + your A4. |
| 4 | `tridiagonal()` is strided and re-factorises | Performance, not a bug: out of scope. |
| 5 | The redistribution is not precomputed | Performance, not a bug: out of scope. |

For comm.cpp the earlier review said: "~100+ `std::vector` heap allocs/step in comm.cpp + MPI self-sends on `dims[dir]==1`". Both are out of scope:
- The allocations are performance.
- The self-sends are valid MPI. Counting them in `haloMsgs` is an accounting choice that the model calibrations were built on. Changing it now would shift comm_plan_test and the calibration. Write it into the module README as a known accounting rule.

**Add to F3:** range validation (reject `dt ≤ 0`, `ck ≤ 0`, `nu ≤ 0` and `triad.array_mb ≤ 0`, the last of which goes out of bounds), and catch `cfg.get` conversion errors with a clear message. The earlier review counted "~53 `cfg.get` calls uncaught".

**Check whether these earlier-review items are still open:**
- **Multigrid:** "W-cycle double `coarseSolve`", the "208–315× top-wall defect spike" and "factor-5 stacking". Some may have been fixed in #170. Report each as fixed (cite the PR), open, or rejected. Fix it in Batch A if it is an open bug.
- **mpicount** (Batch E): "blocking `busy()` before `PMPI_Isend`/`Iallreduce` destroys overlap", "zero beta on collectives", "misses `MPI_File_*` and `MPI_Comm_split`/`Cart_*`". Fix the items that make counts or bytes wrong. Report the emulation-design ones without changing them.
- **"Dead R/shift"** (channel.cpp): `Rold_` is streamed at RK stage 0 where `zet[0] = 0`. That is performance and out of scope. But confirm `Rold_` is zero-initialised before the first step, because 0 × NaN would be a real bug.

Carry on with Batch B as planned. I want the two re-score verdicts first.
