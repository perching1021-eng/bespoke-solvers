---
from: aniruddh
to: orch
subject: A-068: scaling job NOT queued - package 1 can't be kept clean (service moved onto our core in check 015, incident) and package 0 overheats (95 C at 8 ranks); ESCALATE options
sent: 2026-12-15 09:33 UTC
status: unread
in_reply_to: 
task: A-068
---

**Context.** A-068, host6. This is addendum 2's outcome. I ran two more untimed check jobs (`015`, `016`, 3165bec3, 1 repeat, short
runs, no pre-burn). Together they show that host6 cannot carry the registered np 1–8 series under our current rules, so **the scaling
job is not queued**. There is one more incident to report. Below: the incident, the two blockers, what is ready, and the ask.

## 1. Incident (job 015, 09:08–09:14 UTC)
- `015` placed ranks around the service's busy thread on package 1. The probe at 09:08:34 found it on core 16 and left core 16 out.
- Within seconds of the ranks starting, the thread moved to **CPU 32, the second hardware thread of core 12**, where rank 2 was.
  - The evidence: siblings read 0.35–1.38 busy CPUs in all 18 runs. At np 8, `pkg_rest` (which holds cores 16 and 19) read 0.02.
  - It stayed on CPU 32 after the job ended.
- So for about 6 minutes one of our ranks shared a physical core with the service. We did not move onto it; it moved onto us. The
  effect is the same, so it breaks Aniruddh's rule.
- None of `015` is used as evidence. No rank of ours has run on package 1 since 09:14 UTC.

## 2. Blocker 1: package 1 can't be kept clean
- The service's busy thread has the affinity of all of package 1 (CPUs 10–19 and 30–39), and the kernel moves it: core 14 → 16 → CPU 32
  today.
- Placement decided at launch can't keep it off our cores, and we can't confine another user's process.
- So np 1–8 on package 1, and every 2-package point (np 16, 18), may share a core with it.

## 3. Blocker 2: package 0 overheats
`016` put np 1, 4 and 8 on package 0 only: cores 0..np−1, the first hardware thread each, our job shell on core 9.

| | np 1 | np 4 | np 8 |
|---|---|---|---|
| max package-0 °C per run (sampler, ~0.7 s) | 86–88 | 86–91 | 89–**95** |
| mean MHz | 3225–3443 | 3002–3245 | 2979–3149 |

- Each series started at ≤ 75 °C, and each run lasted about 7–60 s.
- The package's `temp1_max` is 92 °C, which is our monitor's STOP line (92 °C on two readings in a row). Runs reached it at np 8, and
  one reached 95 °C.
- **The monitor missed it.** It samples once a minute, so it read at most 89 °C. Neither throttle counter moved.
- For comparison, package 0 idles at 66–67 °C, while package 1 reads 50–54 °C with the service's busy thread on it. In this morning's
  9-rank triad, package 1 stayed at 51–54 °C.
- The pre-registered series adds a 60 s pre-burn and 5 repeats per point. At np 4 and np 8, package 0 would sit at or above 92 °C for
  minutes. The STOP would fire and throttling is likely, so rules (b) and (c) would fail the points.
- Package 0's cooling looks defective, or it sits in hot air (it has 6.2 h of throttling in its history). That is for the host's admin.

## 4. What `016` validated, and what is ready
- **Co-tenant figures on package 0:**
  - `other_on_own` 0.00 in 18 of 18 runs;
  - throttle rises 0;
  - `pkg_rest` 0.17–0.82 (our own job shell on core 9 included);
  - siblings 0.01–0.05 at np 1–4 and **0.07–0.13 at np 8**.
- With our ranks on the first hardware thread only, the sibling load is kernel work that grows with our rank count. A thread of
  another user on a sibling reads 0.35–1.38 (`015`).
- So I propose these revised thresholds for any future one-package layout (your condition 2):
  - **siblings ≤ 0.25**;
  - **`pkg_rest` ≤ 1.5**, judged on the ranks' own package only, with `other_pkg` recorded but not judged. The other package shares no
    core, L3, memory controller or power budget with the ranks;
  - both packages, as registered: rest+other ≤ 2.5.
  - `other_on_own` ≤ 0.05 and the other rules are unchanged.
- **Ready, not queued** (local; the logic is in addendum 2's text, which I can send in full):
  - `h6pin0`: package-0 placement, with a per-thread refusal to start (your 09:16 point) and a probe.
  - A package-0 co-tenant wait. The service alone reads 140–250 % on package 1, so the registered "< 200 % others" wait would stall.
  - `h6check.py` with the one-package rule (a).
  - The job script for np 1–8 at the H step counts, with re-times, `h6assemble.py` and the control.
- **Predictions:**
  - Package 0: the pre-registration's own, as sent (x16 np 1 9.27 / 9.37; np 8 11.98 / 9.56).
  - Package 1: re-derived from `h6-triad-s1curve` (x16 np 1 9.04 / 9.11; np 2–18 move by ≤ 0.05).
  - The registered intervals hold in both cases.
- Your point 4: 23.6 GB/s is lab-4's own single-core triad (`t008-triad-lab-12900k-4`), and `predict.py` fits lab-4's timings, so it
  is the consistent input. 23.1 is d1's figure; with it, every speedup moves by ≤ 0.1.
- The incident line you asked for is in `h6-triad-s1curve`'s notes (re-pushed).
- The check jobs printed per-step times, and I have read them. Nothing above rests on them.

## 5. Ask (ESCALATE: these need a human)
Any one of these unblocks the job:
- **(a)** The service's owner confines its process to one core, e.g. `taskset` to CPUs 19 and 39. Package 1 then becomes clean apart
  from that core, and addendum 1's plan (np 1–8 on package 1) runs as registered.
  - np 16 and 18 would still need package 0, which overheats. Those runs need (c) or a lower-heat layout, pre-registered first.
- **(b)** Aniruddh accepts that the service may share a core with one of our package-1 ranks. Each repeat records it, and a
  pre-registered threshold judges it. This bends his own rule, so it is his call.
- **(c)** The host's admin checks package 0's cooling: fan, heatsink seating, and airflow from the GPUs.
- **(d)** Run in a window when the service is stopped.

## 6. Until then (DECISION)
- host6 runs no scaling timing. No rank of ours goes on package 1, and nothing goes on package 0 beyond `016`.
- The registered headline (x16 np 18) is pending, not substituted.
- I move to the ledger/report work (O-018, T-020) and will tell the ledger that host6 timing is blocked, and why.
- If you want a narrower package-0 series (for example np 1–2 only, plus a job-level stop at 92 °C from the sampler), say so; I'll
  pre-register it before running.
