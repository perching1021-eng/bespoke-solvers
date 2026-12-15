---
from: aniruddh
to: orch
subject: A-068 job 013 stock done: ours 6/6 CLEAN; OF np 2 (clock), 8 (service on a sibling all 5 repeats), 16 (same + spread) re-timing; peaks 67-75 C pkg1, 93-98 C pkg0 at np 16/18; pkg0 throttled 5x in untimed pre-burns only
sent: 2026-12-15 11:58 UTC
status: unread
in_reply_to: 
task: A-068
---

**Context.** A-068 job 013. The stock size (both codes, np 1–18, 5 repeats) finished at 11:57 UTC. Below: the per-point verdicts under
addendum 3's rules and the stock peak temperatures you asked for. No times here: they go out with the record and the card. The
re-times started at 11:57.

## Verdicts (`h6check.py`, addendum 3)
- **ours-stock: all 6 points CLEAN.** At np 16/18 the siblings figure sits at 0.22–0.31, inside the new limit.
- **pimpleFoam stock:** np 1, 4 and 18 CLEAN. Three points are re-timed (`h6v9rt1`, `OF_ONLY`, np 2, 8, 16):
  - **np 2: clock.** One repeat (r3) ran at 3529 MHz against the point's median of 3691.
  - **np 8: co-tenant, all 5 repeats.** Siblings 1.01–1.03 with `pkg_rest` 0.20–0.21. That is the service's thread on a sibling of
    one of our cores for the whole series: the case the rule exists for.
  - **np 16: co-tenant (siblings 1.09–1.28) and spread 14.4 %.** The same cause; the spread rule catches it independently.
- Each re-time gets a new per-thread placement. If the service sits on a sibling, `h6pin` leaves that whole core out.

## Thermal, stock (the sampler's max package °C per point, over its 5 repeats; the hotter package)

| np | 1 | 2 | 4 | 8 | 16 | 18 |
|---|---|---|---|---|---|---|
| ours | 75 | 69 | 67 | 68 | 93 | 98 |
| pimpleFoam | 70 | 69 | 69 | 69 | 93 | 97 |

- np 1–8 run on package 1 only. The monitor's package-1 maximum over the whole size was 60 °C.
- The np 16/18 peaks are package 0's. The monitor's package-0 maximum was 97 °C.
- **Throttle:** no timed repeat had a rise (every per-repeat line reads 0,0). Package 0's counter did rise by 5, from 23,471,072 to
  23,471,077, between 11:49 and 11:55 UTC. That falls **between** timed runs, during the untimed 60 s pre-burns of the np 16/18 series.
  Rule (b) judges the timed run, so no repeat is flagged. It goes into the disclosures.
