_Updated: 2026-12-14 13:07 UTC_

## Now: bug-fix round from the external re-audit
The rule (HUMAN DECISION relayed by orch at 11:23): bug fixes only, bitwise on the headline unless Batch C.
- **Merged:** G #187, B #188, E #189, A #190, the ADR-0007 note #191, the A9 README limits #194, D #193 (orch, 5cc934b2), and ledger §7 #197 (docs, author merge).
- **F (A-066), PR #192: approved by orch; rebased.**
  - 94e90761 merges 5cc934b2. The core README conflict was resolved by keeping both F1 and A9.
  - Lab-4 job 533: ctest 14/14; pre fails robustness; restart.bin IDENTICAL ×4 vs main 5cc934b2.
  - Told orch it is ready to merge (msg ~13:05).
- **D3 (A-064), PR #195: protected docs, needs orch's approval.** It adds the pointer in bench/model/README.md that `structure` is not in the spec and is folded into v11b (orch option (a); no spec `_note`).
- **C (A-063), PR #196: open; gate re-runs HELD for Aniruddh's CFL-target decision** (orch 12:53).
  - Options: (1) keep cfl 1.0: Δt −7.38 %, gates plus a v9.1 re-time; (2) a target of ~1.07–1.08 that keeps today's Δt; (3) leave the controller and document only, in which case drop C1a from #196.
  - Lab-4 job 530 was stopped blind (1.8 min in). 531 and 532 are parked in `results/a063/held/` on lab-4.
  - C2 rejected (orch accepted): comment and README note only (53740b75).
  - Records: `a063-c1-dt-check-lab-12900k-4` (job 529) and `a063-c3-vrms-desk-rescore`.
- **Final REJECTED list sent to orch (~13:06):** the top-wall spike, A2 null-vector, A6 (hardening), F1 in part (Hydra), C2.

## Next
1. When orch relays Aniruddh's CFL decision:
   - Option 1: requeue 530–532 from `results/a063/held` (scripts use C=f60a486b; rebuild at #196's head if the code changed, since only comments and READMEs changed after f60a486b). Then build the card with `results/a063/build_card_a063.py`: it reads `results/a063/conf/{D1-395b,D1-395r,D1-590}` and v9a2's perf inputs, and it is **gates only, not a speedup**. If a gate fails, stop and tell orch. The v9.1 re-time needs idle lab-4 plus a same-model idle machine.
   - Option 2: same, with the chosen `time.cfl` in a063conf.inc's KEYS, disclosed as chosen after seeing its effect.
   - Option 3: revert C1a in #196 (keep C1b, C3, C2) and add a README line that `time.cfl 1.0` ≈ per-cell Courant 1.07–1.08.
2. After #192 merges: set A-066 done (orch merges). Close A-061/A-062/A-064/A-065 when orch sets them done.
3. O-018: the ledger is current to §7. The PDF is built Tue 15 Dec ~11:30 UTC; update §7 if C is decided before then.
4. T-020 Phase-1 report draft #32: fold in §7's content when C is settled.

## Things to know
- lab-5 has MPICH 4.2.3 in results/deps/mpich. Build with `unset CMAKE_PREFIX_PATH` and FFTW from `results/deps/fftw-only-include`, because prefix/include also holds Open MPI's mpi.h.
- d1's STOP is our thermal monitor under the other user's load; leave it in place.
- No timing on lab-3/5, and none on d1/lab-2 while they are loaded. Lab-4 is idle with its queue runner up.
