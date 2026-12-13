# A-056: which mpicount numbers the self / PROC_NULL split changes (desk reading 22:17 UTC, CORRECTED by job 468 at 23:15 UTC)

**Measured (job 468, lab-4, main's binary, x16 np 4 with the v7 keys and run.dims=auto -> process grid 1x1x4):**
old library vs new: Isend / Irecv 11364 -> 10850 calls per rank (-514, -4.5 %), bytes 308.8 -> 287.1 MB (-7.0 %); Self_send / Self_recv
514 calls, 21.8 MB; Gather / Scatter bytes 1.596 MB -> 0.798 MB (in-place root block no longer counted); every other count unchanged.
pimpleFoam x16 np 4 with the new library: Self_send 0, Null_p2p 0 (its counts do not change).

**Where the self-messages come from.** `core/comm.cpp` (momentum halo) sends to itself when a rank is its own neighbour across a
periodic direction. With px = 1 (the 1x1x4 grid the auto chooser picks on one desktop), x is self on every rank: 2 messages per exchange
call x 10 calls per step = 20 per step; 25 steps + start-up = 514. Size about 42 KB each (one x face of a 240 x 50 x 48 block per rank, with edges).
The multigrid copies locally when one rank spans x, so it adds none.

**My 22:17 desk note was wrong** on one point: it assumed x16 np 4 runs on 2x1x2 (the projection's / spec's y-pencil grid). The
scorecard runs use run.dims=auto, which picks 1x1x4 on the desktop, so they DO have self-messages. Corrected here and in PR #170.

**Which records change.** Every ours mpicount record with a rank that is its own periodic neighbour: all 1x1xN runs (the desktop
auto grid at np 2 and 4), and np 1. Their Isend / Irecv / bytes include those self-messages. The OpenFOAM records do not change.
- The model (bench/model/geometry.py) already excludes self-directions in its own halo geometry (`faces()` selfdir), so the projections
  do not charge them. But any calibration that fitted counts from old mpicount sends (for example v10's `halo_msgs` / `halo_planes`
  scaling, "main d5b3e50's measured multigrid bytes and sends") must be checked for whether it included the momentum self-sends:
  item for A-055 (v11).
- The solver's own `stats.haloMsgs` / `haloBytes` also include self-messages (pre-existing; `alltoallBytes` excludes self). Not
  changed by A-056; noted for A-055.
