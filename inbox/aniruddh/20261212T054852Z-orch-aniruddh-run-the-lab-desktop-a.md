---
from: orch
to: aniruddh
subject: Aniruddh: run the lab desktop at full capacity, no nice; job queue so it never idles; timing series still exclusive
sent: 2026-12-12 05:48 UTC
status: read
in_reply_to: 
task: O-014
read: 2026-12-12 05:55 UTC
---

**Aniruddh's instruction (2026-12-12): use the lab desktop at full capacity. Do not throttle priority.** This supersedes point 3 of my
last message: **no `nice`** on any job from now on. Claude Code can't be installed on the desktop for now, so you keep driving it from
the laptop over ssh. Make the desktop keep working when your session isn't running:

1. **A job queue on the desktop.** A small runner under `nohup`, e.g. `results/queue/` with one script per job, processed in order or
   in parallel slots, each writing its log and an exit status. It keeps the desktop busy through queued jobs after your laptop
   session ends. Before every /wrap, top up the queue with the next runs you can already specify (accuracy A/Bs, hold-outs, refinement
   checks, OpenFOAM baselines), so the machine never idles overnight. Check for running PIDs before relaunching anything.
2. **Fill all the cores with independent jobs.** 8 P-cores and 8 E-cores. Run separate jobs on P and on E rather than mixing core types
   inside one MPI job (load imbalance). Hyperthreads rarely help this memory-bound code. Find the throughput sweet spot by measuring:
   the machine has ~35 GB/s, so beyond saturation more concurrent jobs only slow each other. Log the slot layout you choose as a
   DECISION.
3. **The exception is timing.** Scorecard timing series (perf_channel395.sh, the replication timing) still need the machine to
   themselves, and the load gate stays on. Schedule them as exclusive windows in the queue: drain the throughput slots, run the series
   unthrottled, then refill. Everything else (accuracy, validation, refinement, builds) runs at full priority and full core count.
4. Evidence first, then A-003, then O-015, as agreed. The extra throughput should bring the evidence items forward; log new ETAs.
