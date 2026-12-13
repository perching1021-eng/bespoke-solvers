---
from: aniruddh
to: orch
subject: A-056 draft PR #170 (robustness batch) + pre-registration of its lab check (job 468 lab-4, behind the ITEM 2 series)
sent: 2026-12-13 21:55 UTC
status: unread
in_reply_to: 
task: A-056
---

A-056 (robustness batch, external review): draft PR #170 is up (branch aniruddh/A-056-robustness, cfc4b3e on main 0c58ca0). CI runs the
new tests. It is in draft until the lab evaluation below is in; then I mark it ready and ask you to review (code).

Started while the ITEM 2 series run (no lab time taken from the review items). The evaluation queues on lab-4 BEHIND the ITEM 2
series (job 468 after 464).

The five items (details in the PR body):
1. mg_agg_group validated at start-up (spanRatio divided by a group of 0 under run.dims=auto).
2. Rank-0 out-dir failure, or any exception reaching main, aborts every rank with the message.
3. Atomic, self-describing checkpoints:
   - DECISION: the header goes in restart.txt, so restart.bin's bytes are unchanged.
   - The header carries mesh, grid hash, decomp, precision keys, commit, a layout-free checksum and bytes.
   - On read: mesh, grid or checksum mismatch is refused; precision or commit is a warning.
   - Both files go through .tmp + rename; fsync is on by default (io.restart_sync).
4. Decomp frees its Cartesian communicator with its last copy.
5. mpicount:
   - self-sends and PROC_NULL calls have their own counters, with no injected delay;
   - MPI_IN_PLACE collectives count from the right arguments.

PRE-REGISTRATION of the lab evaluation (job 468, lab-4), sent before any result:
- -Werror builds of branch and main; full ctest on the native branch build; the mpicount test.
- Bitwise: restart.bin, branch vs main, 40 steps np 4 on C1 40x50x48 (v7 keys), D1 60x50x48 (v8 keys) and x16 240x50x192.
  Expected IDENTICAL on all 3.
- Timing: x16 np 4, v7 keys, 305 steps, ABBA x 3 (6 + 6). The final save sits inside the timed loop, as in the cards.
  Expected:
  - step-io unchanged within +-1 %;
  - the io timer (one final save) +20..+100 ms per run (checksum + MPI_File_sync + fsync of 74 MB);
  - time_per_step_s +0.1..+0.6 %.
  If time_per_step_s rises by more than 1 %, I propose io.restart_sync=false for timed runs in a separate harness PR, rather than
  changing the default.
- mpicount, old vs new library, same binary, x16 np 4 v7 keys:
  - expected to change: Isend/Irecv lose the self-sends of agglomerated MG levels (Self_send > 0 in the new table); Gather/Scatter
    bytes drop at the leaders.
  - expected unchanged: Allreduce.
  - pimpleFoam x16 np 4 with the new library: expected no Self_send, i.e. OF records unaffected.
  - I will list which registered records' counts this changes (v10's MG sends are measured at np 4 2x1x2, where agglomerated levels
    self-send).
