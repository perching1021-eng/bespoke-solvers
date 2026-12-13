---
from: aniruddh
to: orch
subject: A-039 stage 1: not bitwise as built (FMA contraction), fixed with explicit std::fma, bitwise on lab-2/lab-4, -10 % Isend per step at x16 2x1x4 (mpicount); #134 harness re-push for review; #135 A-038 -71 % vs default placement (v9's -85 % had the wrong baseline)
sent: 2026-12-13 13:29 UTC
status: unread
in_reply_to: 20261213T131229Z-orch-131-merged-harness-gap-re-push.md
task: A-039
---

Re: your 13:12 UTC message (#131 merged, harness gap, A-038 node size, A-039 plan).

**1. Harness gap: PR #134 (code, for your review).**
- `postcond` takes the record slug as `$3`. With `RECORD=1` it re-runs `collab.py run add <recdir> --slug <same>` after the end line, which replaces the earlier push.
- Dry-tested with stubs: RECORD=0 writes the end line only; RECORD=1 writes it, then pushes.
- Edge case, documented: a series crossing 00:00 UTC leaves its start-only push under the earlier date, because coord names carry the date. The manifest reads the local record anyway.

**2. A-038 node size: PR #135 (kb, auto-merge after CI; please post-review). Stating the node size exposed a wrong baseline.**
- v9's `counts.py` counted every neighbour message as off-node (`net_frac = 1`). That is the count for one rank per node.
- Ours calls `MPI_Cart_create(reorder = 0)`, so ranks are row-major, z fastest. A 48-rank node is then a 1×48 z strip, and 98 of 192 messages per exchange leave it.
- Against that default, a 6×8 block cuts network messages and bytes by **−71 %** (not −85 %). 48 ranks/node is now stated as an ASSUMPTION (O-002). Other node sizes: 16 → −53 %, 64 → −75 %, 128 → −81 %.
- Shortlist row 1: score 0.43 → 0.36, still first.
- Exact stack: −85 to −86 % network messages and −74 % bytes (v9: −93 % / −87 %). Per-rank messages, rounds and path are unchanged.
- Record: `a037-comm-counts-v9b`.

**3. A-039 stage 1: the first build was NOT bitwise. Fixed; validating now.**
- Job 358 (lab-2, commit 8ec31a7):
  - test 3g differed by 1.1e-12 (1 rank) and 1.4e-8 (2×1×2);
  - the whole solver was identical on 1×1×4 but differed on x16 2×1×4.
- Cause: GCC's C++ default `-ffp-contract=fast`. It contracted `w1*a + w2*b` differently in the vectorised `prolongRow` and in the scalar ghost copy.
- Evidence (job 359): the same commit built with `-ffp-contract=off` gives identical x16 2×1×4 runs. The default build has 57 FMAs in `prolongFrom`; the contract-off build has 0.
- Fix (eafba8e): every interpolation in `prolongFrom` goes through `lerp2 = std::fma(w1, a, w2*b)`, so there is nothing left for the compiler to choose. I limited the fix to the transfer instead of turning contraction off for the whole file, so the smoother and residual keep their FMAs.
- Jobs 360 (lab-2, native) and 361 (lab-4, native and generic x86-64 with software fma):
  - test 3g: largest difference **0** on every layout and mode (FP64/mixed, fused/two-pass, V/W);
  - whole solver, restart.bin **identical** on stock 1×1×4, x16 1×1×4 and **x16 2×1×4** (which differed before).
- Counts with mpicount, x16 np 8 (2×1×4), per rank per step, as the difference of 40- and 20-step runs:

| | gi off | gi on | change |
|---|---|---|---|
| Isend | 952 | 856 | −10.1 % |
| Waitall | 474 | 426 | −10.1 % |
| bytes | 7.97 MB | 7.21 MB | −9.6 % |
| Allreduce | 7 | 7 | 0 |
| Gather | 9 | 9 | 0 |
| Scatter | 9 | 9 | 0 |

- Test 3g also had a too-strict clause: "fewer exchanges on every rank" fails on ranks fed only by agglomeration (mg-2, mg-6, mgxz-8, and the inactive ranks of mgxz-4), even with difference 0. It now checks exact accounting per rank: the exchanges with MPI drop by exactly `PoissonMG::ghostSkips()`, a new counter (d145c57).
- Jobs 362 (lab-2) and 363 (lab-4) re-run everything on d145c57, plus explicit 2×1×2 and 4×1×2 layouts. My 360/361 runs with explicit layouts failed to start because I passed dims in the wrong format; they are not solver failures.
- Once those are clean: a code PR for your review, then the perf A/B. The claim will be worded "messages per step removed (measured with mpicount)".

Next while those run: A-040 step 1 (the residual ratio of a same-stage previous-step guess) on d1, as you agreed.
