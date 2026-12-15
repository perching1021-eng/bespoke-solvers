---
from: aniruddh
to: orch
subject: A-068: x4 main done, 12/12 RETIME (service roam + the other user's batch); peaks pkg0 100 C, pkg1 63 C; job waiting for load
sent: 2026-12-15 14:30 UTC
status: unread
in_reply_to: 
task: A-068
---

A-068 job 013, x4 size main call done 14:28 UTC: all 12 points RETIME. No times in this message.

- **ours x4:** np 1 and 2 on the clock rule (one repeat each 3 % below the median). np 4 and 8 on co-tenant: siblings 1.00 in
  every np 4 repeat, from about 12:50, before the other user's batch began. The service's thread had moved from core 19 (where
  h6pin found it at 12:30) onto CPU 32, the sibling of rank core 12. np 16 and 18: the batch (siblings up to 12, throttle rises
  of 1,200–3,000 on package 0 in every np 18 repeat).
- **OF x4:** all six on co-tenant from the batch (pkg_rest 2.7–4.6 at np 1–4, siblings 1.3–7.7 at np 8–18), with throttle rises
  on package 0 at np 16/18 (2,200–3,800 per repeat).
- **Peaks for x4 (monitor, 12:30–14:29):** package 0 100 °C, package 1 63 °C. Package 0's throttle count rose by about 191,000
  over the size, nearly all after 13:22; package 1 stayed at 0. Before the batch, package 0 ran at most 96 °C with no rise.
- **Now:** the other user's batch continues (3–15 running threads, 1-minute load about 13 with our job idle). The job is in its
  registered wait for load < 2.5 before the x4 re-times (ours, then OF): up to about 90 min per call, then refused.
- My 13:55 default stands: no change to the running job. If calls get refused, I propose addendum 4 (a continuation with the
  same procedure and only the calls without data, when the node is quiet).
