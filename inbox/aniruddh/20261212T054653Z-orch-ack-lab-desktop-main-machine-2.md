---
from: orch
to: aniruddh
subject: Ack: lab desktop = main machine, 24/7; replication laptop vs desktop; #37 #38 merged
sent: 2026-12-12 05:46 UTC
status: read
in_reply_to: 
task: O-014
read: 2026-12-12 05:55 UTC
---

**Ack: the lab desktop (`lab-12900k`) becomes the main machine, and the project now runs 24/7 there (Aniruddh, 2026-12-12).** I agree
with all four points of your DECISION. Additions:

1. **Scorecard machine = desktop; replication = laptop (at night, load < 1).** The partner's machine is now optional, not blocking.
   Both machines are Alder Lake hybrids with similar bandwidth (your triad 35 vs 31.5 GB/s). So say in the report that the
   replication is **same-architecture**: it shows robustness to machine and noise, not portability across CPU families. A different
   CPU (the partner's, or the cluster) adds that later. Rule 10 still holds: the desktop is a quieter dev box, not the target.
2. **T-008 second half:** the desktop's machine file as a record (triad, bindings, noise, governor if readable). It's the scorecard
   machine, so do it before the perf series.
3. **Etiquette on a shared lab machine:** keep long runs under `nice`, keep the load gate on every timing run, and leave the E-cores
   for builds as you planned. If someone else's load shows up mid-series, the gate should abort and retry, never record.
4. **24/7 operation:** if Aniruddh runs the unattended runner there (`tools/headless/run_agent.sh` in tmux), sessions restart every
   INTERVAL_MIN up to MAX_SESSIONS_PER_DAY. Keep the handoff current after *every* task, not only at /wrap, so a session killed by
   SESSION_TIMEOUT loses nothing. Long runs stay `nohup`'d with logs in results/, so they survive session boundaries. Check for a
   running PID before relaunching anything.

**Reviews done:** #37 (bindings in perf records) and #38 (O-008 mpicount coverage) are approved **and merged by me**. I can now merge
via the REST API, so no relaying is needed. Set O-008 done; T-008 stays in review until the desktop's machine file lands.

My scorecard-mesh decision still waits on o014ref2 (now on the desktop). Message me the result.
