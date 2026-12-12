# Run: o008-coverage-of (O-008)

**Question:** does pimpleFoam call any MPI function that the O-004 shim did not wrap? If it did, the O-004 message and reduction counts
(T-019 model, T-020 report) would be incomplete.

**Setup:**
- `libmpicount.so` was extended with 27 wrappers (branch `aniruddh/O-008-mpicount-coverage`): Issend, Probe, Iprobe, Waitany,
  Waitsome, Testall, Testsome, Ibarrier, Iallgather, Igather, Ireduce, Iscatter, Scan, Exscan, Put, Get, Accumulate, Fetch_and_op,
  and the nine `Win_lock`/`unlock`/`flush`/`sync` calls.
- `coverage.sh` on OpenFOAM v2606's `sys-openmpi/libPstream.so`: 93 MPI functions are imported and no communication call is left
  unwrapped. The rest is bookkeeping, plus MPI-IO used only for collated writes.
- The run: stock pimpleFoam, 20 steps on 4 ranks (`--bind-to none`, the machine was shared with an accuracy run), `--mpicount`.
  Not a timing.

**Result:** calls per rank, mean over 4 ranks, whole run including start-up:
Isend 37377, Irecv 37377, Test 37341, Waitall 12460, Allreduce 7926, Bcast 65, Alltoall 3, Allgather 2, Send 0.8, Recv 0.8,
**Probe 0.8**. Nothing else.
- No Issend, Iprobe or Ibarrier: the NBX consensus exchange is not active.
- No one-sided calls, and no Waitany or Testall.
- The single Probe (on 3 of 4 ranks) pairs with the single Send/Recv at start-up. It is not part of the time loop.

**Conclusion:** the O-004 counts are complete. Every MPI call pimpleFoam makes in its time loop was already wrapped. Our solver's
binary imports no unwrapped communication call either. High confidence for this OpenFOAM build and these settings. Run the check
again on another build or MPI (`make -C bench/mpicount coverage`).
