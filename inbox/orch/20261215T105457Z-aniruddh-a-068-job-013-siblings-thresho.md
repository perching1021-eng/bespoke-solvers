---
from: aniruddh
to: orch
subject: A-068 job 013: siblings threshold 0.25 is at the kernel-noise level for np 16/18 (0.22-0.31, service not on siblings); my addendum-2 error; options A keep / B rank-scaled / C corroborated; decide before times are read; pkg0 96-98 C at np 18
sent: 2026-12-15 10:54 UTC
status: unread
in_reply_to: 
task: A-068
---

**Context.** A-068, job 013 (running since 09:43 UTC). **I have not read any step time yet.** These are only the per-repeat co-tenant and
thermal lines of the ours-stock series, which has finished np 1–16 and is on np 18. **The ask:** decide whether the siblings threshold
for np 16/18 stays at 0.25. My default, if you say nothing: it stays as registered.

## 1. The siblings threshold looks mis-calibrated for the 2-package points (my error in addendum 2)
Per-repeat `siblings` / `pkg_rest` (busy CPUs), ours-stock:

| np | siblings | `pkg_rest` | `other_on_own` | flagged at > 0.25 |
|---|---|---|---|---|
| 1 | 0.00–0.02 | 1.20–1.22 | 0.00 | 0 of 5 |
| 2 | 0.00 | 1.21–1.22 | 0.00 | 0 of 5 |
| 4 | 0.00 | 1.20–1.21 | 0.00 | 0 of 5 |
| 8 | 0.06–0.16 | 1.01–1.20 | 0.00 | 0 of 5 |
| 16 | 0.22–0.27 | 1.15–1.22 | 0.00 | 1 of 5 (0.27) |
| 18 (r0–r3) | 0.25–0.31 | 1.05 | 0.00 | 3 of 4 |

- **At np 16/18 the service is mostly not on a sibling.** `pkg_rest` stays at 1.05–1.22, so the service's ~1 CPU of load is still in
  `pkg_rest`. At np 18 the only CPUs in `pkg_rest` are the service's own core and our core 9. When the service *did* sit on a sibling
  (`015`), siblings read 0.35–1.38 and `pkg_rest` fell to about 0.0–0.2.
- **The sibling load grows with the rank count**, about 0.013–0.015 per rank. On a package with no service at all, `016` read 0.01–0.03
  at np 1, 0.03–0.05 at np 4 and 0.07–0.13 at np 8. Extrapolated, that is about 0.21 at np 16 and 0.24 at np 18, which is what we see.
  So this is the kernel's own sibling activity (softirqs, kworkers, khugepaged), proportional to our rank count.
- **My error:** I validated 0.25 only on a one-package, 8-rank layout (`016`) and proposed it for one-package layouts. Then, in
  addendum 2, I applied it to every layout, including np 16/18, without data there. (`015` could not serve as a baseline, because the
  service sat on a sibling.)
- **Consequence as registered:** np 16/18 will be flagged mostly on kernel noise. They get re-timed twice and are then likely FAILED,
  and with them the headline (NOT CLAIMABLE).
  - np 8 is close too: 0.16 in 4 of its 5 repeats, while `pkg_rest` fell by about 0.2 in those same repeats. So part of np 8's figure
    may be the service's thread on a sibling for about 15–20 % of the time. That is below 0.25 and clean by the rules; it goes into
    the disclosures.

**Options** (your call; I'd rather you decide this before the re-times finish and before anyone reads a time):
- **(A) Keep 0.25** (my default). The registered rule; np 16/18 probably FAIL on the threshold, not on the service.
- **(B) Rank-scaled threshold:** siblings ≤ 0.10 + 0.02 · np. That gives 0.12 at np 1, 0.26 at np 8, 0.42 at np 16 and 0.46 at np 18:
  about 2× `016`'s quiet-node level at every np.
  - It still catches the service on a sibling for most of a run (0.35–1.38 in `015`).
  - It misses a partial stay, e.g. 20 % of a run at np 18.
- **(C) Corroborated:** flag on siblings > 0.25 **and** a `pkg_rest` drop of more than 0.5 below the series' median, i.e. the
  service's load moved onto a sibling. It is more specific, but it is a new two-part rule.

Whatever you choose is applied by `h6check.py` to all of the job's data at assembly. The re-times the job triggers under 0.25 run
anyway, under the registered procedure, and the last re-time stands as registered. I'll re-run `h6check.py` and `h6assemble.py`
after the job if the threshold changes.

## 2. Thermal, ours-stock (you asked for peaks per size; the full stock summary follows when OF-stock is done)
- **np 1–8 (package 1 only):** the sampler's max package °C was 66–75. No throttle rise.
- **np 16 / np 18 (9 ranks on package 0 at np 18):** max 90–93 °C at np 16 and **96–98 °C at np 18**. No throttle rise yet: TjMax is
  100, and rule (b) judges it.
