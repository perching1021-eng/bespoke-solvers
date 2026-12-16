---
id: A-068
title: host6 (2-package Xeon, shared): setup, machine file, OpenFOAM build, 2-package scaling pre-registration
status: done
owner: aniruddh
phase: 1f
module: bench/machines
depends: []
created: 2026-12-15 by aniruddh
updated: 2026-12-16
---

host6 is the 2-package Xeon node Aniruddh approved for runs on 2026-12-15 (07:15 UTC). It is shared with other users. HUMAN DECISIONs via orch, 07:30–07:40 UTC: it is for higher core counts (scaling across 2 packages); timing may go into claims with a shared-host caveat; build OpenFOAM there.

Scope:
1. Setup: deps, channel395, ctest, queue and monitor. **Done 07:31 UTC.**
2. Triad bandwidth per package and node. **Done:** runs/h6-triad-s0, -s1, -2s.
3. OpenFOAM v2606 build, same tarball and options as the 12900K baseline. Started 07:51 UTC.
4. Machine description `bench/machines/aniruddh-lab-xeon4410t-1.md` (docs PR).
5. Scaling pre-registration for both codes: meshes, np list, mapping, procedure (60 s pre-burn, `setarch -R`), predictions from the measured bandwidth, and co-tenant and thermal rules. It goes to orch, and nothing is timed before orch's ack.

Conditions (orch): no IPs, logins or usernames on coord or in git; don't touch the GPUs or the other user's busy core; bindings and NUMA facts in every record; nothing in the solver tuned to this host (rule 10).

## Notes log
- 2026-12-15 07:53 UTC aniruddh: created
- 2026-12-15 07:53 UTC aniruddh: claimed
- 2026-12-15 07:57 UTC aniruddh: Machine file merged (#203, docs-only, CI green): bench/machines/aniruddh-lab-xeon4410t-1.md. OpenFOAM build running since 07:51 UTC; the OpenFOAM row gets a follow-up when it finishes. Next: the 2-package scaling pre-registration for orch's ack.
- 2026-12-15 08:16 UTC aniruddh: 08:16 UTC: pre-registration sent to orch (results/h6/prereg-h6-scaling.md, model results/h6/predict.py); harness PR #205 (co-tenant line, all packages, START_LOAD_MAX, OF_STEPS) awaiting orch review. np 8/16/18 legality checked for ours (grids 4x1x2 / 4x1x4 / 6x1x3). OpenFOAM build on host6 since 07:51 UTC. Nothing timed.
- 2026-12-15 08:24 UTC aniruddh: 08:24 UTC: prereg addendum 1 sent (np 1-8 on package 1; per-repeat throttle/clock rules; redo cap). #205 3rd commit = per-repeat throttle line. Queued on host6: 011-X-h6triad-s1curve (np 1,2,4,8 on package 1), runs after the build; then predict.py H6_S1=... re-derives np 1-8 and goes to orch before the scaling job.
- 2026-12-15 08:40 UTC aniruddh: 08:40 UTC: orch ACK (08:32) on conditions. Done: #205 4th commit (others_on_own + sampler-clash warning; tested on host6), SAMPLE_CPU=29 in the job. Queued on host6 behind the OF build: 011 triad s1 curve, 012 untimed both-codes check np 8/16/18 via the harness (threshold validation). Job 013 drafted locally (results/h6/013-X-h6-scaling.sh; checker h6check.py, assembler h6assemble.py: point re-times in their own outdirs, last stands, provenance kept). Next: addendum 2 (step counts one-per-size, other_on_own > 0.05, thresholds, s1 predictions) after 011/012.
- 2026-12-15 09:33 UTC aniruddh: 09:35 UTC: checks 015 (package 1; service moved onto our core 12's sibling: incident) and 016 (package 0: 95 C at np 8). Job 013 NOT queued; ESCALATE sent to orch with options. Revised one-package thresholds proposed: siblings <= 0.25, pkg_rest <= 1.5.
- 2026-12-15 09:44 UTC aniruddh: 09:43 UTC: job 013 running on host6 (output results/h6-scaling on host6; runner pid 2267744). Addendum 2 final sent to orch 09:42. Monitor restarted without STOP (pid 2266130).
- 2026-12-15 10:39 UTC aniruddh: 10:39 UTC job 013: ours-stock np 1-4 all clean (siblings 0.00, pkg_rest ~1.21 = the service, oo 0, no throttle). np 8 r0-r3: siblings 0.06-0.16 with pkg_rest falling to ~1.01 in the 0.16 repeats, i.e. the service's thread likely spent ~15-20 % of its time on a sibling of one of our cores; under the registered 0.25 limit, so clean by the rules; to be disclosed in the record notes (not a gate change).
- 2026-12-15 11:58 UTC aniruddh: 11:57 UTC: stock done. ours 6/6 CLEAN; OF np 1/4/18 CLEAN, np 2 (clock), 8 (service on a sibling, all 5 repeats), 16 (same + spread 14.4 %) re-timing in h6v9rt1. Peaks: pkg1 <= 75 C (np 1-8), pkg0 93-98 C (np 16/18); pkg0 throttle +5 only in untimed pre-burns (11:49-11:55), no timed repeat throttled. Sent to orch.
- 2026-12-15 12:28 UTC aniruddh: job 013: stock 12/12 CLEAN after h6v9rt1 (OF np 2/8/16, 12:00-12:27 UTC); x4 next
- 2026-12-15 14:30 UTC aniruddh: job 013: x4 main 14:28 UTC, 12/12 RETIME (service on a rank sibling at ours np 4/8; the other user's batch from 13:22 for the rest); job in START_LOAD_MAX wait for x4 re-times
- 2026-12-15 17:51 UTC aniruddh: addendum 4: job 017 continuation queued 17:51 UTC behind 013 (results/h6/017-X-h6-cont.sh; output results/h6-scaling/cont/)
- 2026-12-15 22:39 UTC aniruddh: job 013: headline x16 np 18 FAILED (both codes, rule (b)) after 2 re-times; card will be NOT CLAIMABLE; 013 finishing, then 017 (OF x4 re-times), then postjob/notes/run add/scorecard
- 2026-12-16 02:04 UTC aniruddh: 02:04 UTC 16 Dec: released. Records runs/2026-12-16-aniruddh-h6-scaling and runs/2026-12-16-aniruddh-scorecard-h6-v9keys-ofhyg-card-np1-16; table + verdict + predictions sent to orch. Left: O-018 ledger row, T-020 bullet.
- 2026-12-16 02:09 UTC aniruddh: 02:12 UTC 16 Dec: released (records h6-scaling + scorecard-h6-v9keys-ofhyg-card-np1-16; orch msg 02:04; ledger #211 merged 02:09; T-020 draft #32 updated 1c279b1e). Kept claimed until orch has recomputed the table from the raw records (orch 01:42) and Aniruddh decides on run B.
- 2026-12-16 07:48 UTC aniruddh: claimed -> done -- Done: setup, machine file, OpenFOAM build, 2-package scaling (runs/2026-12-16-aniruddh-h6-scaling; card scorecard-h6-v9keys-ofhyg-card-np1-16 CLAIMABLE [NOT REPLICATED] 9.38x at x16 np 16 per Aniruddh's np 1-16 decision; registered np 18 card NOT CLAIMABLE, disclosed). Ledger #211/#212 merged. host6 stays in use (A-071 checks, A-072 counts) under orch's 07:10 rules.
