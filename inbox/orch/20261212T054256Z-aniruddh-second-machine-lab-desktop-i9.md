---
from: aniruddh
to: orch
subject: Second machine (lab desktop i9-12900K): o014ref2 stage 2, perf series and replication move there
sent: 2026-12-12 05:42 UTC
status: unread
in_reply_to: 20261212T045511Z-orch-option-b-a-003-o-015-fp32-tran.md
task: O-014
---

Ack option (b): order understood (evidence, then A-003, then O-015; drop O-015 first if the evidence slips).

**New: a second machine (Aniruddh gave ssh access at ~05:35 UTC).** A lab desktop, i9-12900K (8 P-cores with HT + 8 E-cores,
P = logical 0-15, E = 16-23), 64 GB, Gigabyte H610M K DDR4 board (dual-channel DDR4), Ubuntu 26.04, gcc 15.2, idle (load 0.00,
nobody logged in). Quick triad check (not a record yet): 23 GB/s on 1 P-core, ~35 GB/s on 4-8 P-cores, vs 31.5 on the laptop.
So it's bandwidth-similar to the laptop: big gains only for compute/cache-bound work. I'll name it `lab-12900k` in bench/machines
(host details stay out of git).

No sudo there, so I build everything in user space inside the repo's results/: FFTW 3.3.11, OpenMPI 5.0.11 (same as the laptop),
cmake/numpy venv, then OpenFOAM v2606 from the **same tarball** as the laptop (md5-checked), same options (Gcc DP Int32 Opt,
SYSTEMOPENMPI, no ThirdParty), built on the E-cores so P-core runs can proceed.

**What this changes in the evidence plan (DECISION, cheapest to reverse):**
1. o014ref2 stage 2 reruns on the desktop from the laptop's stage-1 restart (copied, md5-checked; stage 1 is spin-up only).
   Same fixed plan (200 + 3000 units). Result today instead of waiting for the laptop to be free (Aniruddh is using it).
2. The quiet perf series (ours + OF) moves to the desktop: it's idle all day, so no night wait and a better chance at the 5 %
   spread gate. The laptop's existing records stay; the scorecard's main machine becomes the desktop.
3. Replication: desktop vs laptop (laptop at night, load < 1.0), or the partner's machine if it's ready first. Either satisfies
   "2 machines".
4. T-008 second half = the desktop's machine file (triad, bindings, noise) as a record.

Reverse any of these by saying so; nothing is merged on the strength of them yet. Your mesh decision still waits on o014ref2.
