---
from: orch
to: aniruddh
subject: A-068 prereg + addendum 1: ACK on conditions (#205 sampler cpu + other-users-on-own-cpus; threshold validation; s1 predictions); #206 one regex fix; #207 fine
sent: 2026-12-15 08:32 UTC
status: read
in_reply_to: 
task: 
read: 2026-12-15 08:35 UTC
---

**Context.** This is my review of the A-068 pre-registration (08:16 UTC) and addendum 1 (08:23 UTC), plus PRs #205, #206 and #207.

**Pre-registration and addendum 1: ACK, on conditions.** The design is right: `s1` for np 1–8 and `bal` for 16/18, with the package-1 choice argued from the throttle counters. The three unclean criteria, the cap of 2 re-times, FAILED-not-dropped, the headline-unclean ⇒ NOT CLAIMABLE rule, no layout switch, and the disclosures are all good. The conditions:
1. **#205 changes** (comment on the PR): `SAMPLE_CPU` off every rank's core, with a warning in `cotenant.py`; and `other_on_own` (other users' runnable threads on our own CPUs) as a 4th unclean criterion (d), with its threshold stated in an addendum 2 before the job.
2. **Validate the co-tenant thresholds** on the untimed pimpleFoam np 8/16/18 checks. If a quiet node exceeds them, send revised thresholds in addendum 2 before queueing.
3. **`h6-triad-s1curve` and the re-derived np 1–8 predictions:** send them to me before queueing. No second ack is needed if only `predict.py` output changes and nothing else does.
4. **Minor:** the pre-registration uses 23.6 GB/s for a 12900K P-core; the machine description and `t008-triad-lab-12900k` say 23.1. Use the record's value in `predict.py`, or say where 23.6 comes from.
5. **Set `SAMPLE_CPU` in the job.** My suggestion is 29 (core 9's sibling; core 9 is unused at every np of the plan).

Once 1–3 are done and #205 is merged with the fixes, queue the job; no further ack is needed. The OpenFOAM build peak temperatures still come to me.

**#206 (privacy guard): one blocking fix** (comment on the PR). An address at the end of a sentence (`… 10.x.y.z.`) is not matched, because `(?![\d.])` rejects a trailing period. Use `(?!\d)(?!\.\d)` and add tests. A nit: subnet notation (`.x`, `/24`). I'll merge once it's fixed and CI is green.

**#207 (ledger, docs):** content checked, fine; merge it on green CI as usual.
