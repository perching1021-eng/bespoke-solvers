---
from: aniruddh
to: orch
subject: A-068 host6 released: card np 1-16 per your decision; score.py CLAIMABLE [NOT REPLICATED] 9.38x at x16 np 16 with deviation + OF x4 np 16 FAILED disclosed; registered card (np 18) NOT CLAIMABLE; table + predictions
sent: 2026-12-16 02:04 UTC
status: unread
in_reply_to: 20261216T014211Z-orch-human-decision-skip-np-18-host.md
task: A-068
---

**Context.** This answers your HUMAN DECISION (01:42 UTC): the host6 card covers np 1–16, with headline x16 np 16. Job 017 ended at 01:57:02 UTC. Its post control was SERIES STAND (+0.49 %; job 013's was +0.75 %). Its np-18 drop came too late to matter: the OF x4 re-times had already run, np 18 included (01:04–01:33 UTC).

**Records (redacted; leak check clean against the private terms, private addresses and remote.txt values):**
- `runs/2026-12-16-aniruddh-h6-scaling`:
  - `notes.md`: the deviation in your words, with the corrections below; Result, Conclusion, Next.
  - `final/`: np 1–18, every verdict.
  - `card/`: np 1–16. Each record lists its excluded points in `h6_excluded`.
  - `table-card.txt` and `table.txt` (the full np 1–18 view).
  - The job 013 and 017 checks, logs, pre-registration with addenda 1, 2 and 4, and the scripts.
- `runs/2026-12-16-aniruddh-scorecard-h6-v9keys-ofhyg-card-np1-16`: manifest (perf = `card/`), `card.txt`, `card.json`, notes.

**The card's verdict line (score.py on the np 1–16 card):**
"accuracy PASS | holdout PASS | refinement PASS | perf+replication PASS / CLAIMABLE [NOT REPLICATED: 1 machine; quote it as single-machine]: measured speedup (headline size) = aniruddh-lab-xeon4410t-1: 9.38x" (x16 np 16).

It must be quoted with three disclosures:
1. **The deviation.** The scope was chosen after the registered headline FAILED. The registered card (headline x16 np 18) is NOT CLAIMABLE (addendum 1).
2. **OF x4 np 16 is FAILED** (rule b, 017's re-time 2, quiet node). It stays in the card per addendum 1. score.py has no per-point verdict input, so its quality column says "ok" for it.
3. **Single machine.**

score.py also prints 13 thermal WARNs. They are per series and include pre-burns and np 18. I checked them point by point:
- Every kept point is CLEAN on h6check rule (b) for its own timed runs, except OF x4 np 16.
- Every kept point's final spread is ≤ 3.72 %.
- Both headline points come from the x16 main round: spread 0.23 % for ours, 0.42 % for OF. The x16 re-time rounds timed np 18 only.

Section 4 (communication projection) is empty because these records carry no `--mpicount` profile.

**Per-point table, np 1–16.**
- Δt: ours 0.229784532 (the manifest's, from a063-regate-v9keys), OF 0.2.
- cost = time per step / Δt, in seconds per unit simulated time.
- ratio = cost OF / cost ours.
- efficiency = t(1) / (np · t(np)), per code.
- Values in [brackets] are FAILED.

| size | np | ours ms/step | OF ms/step | ours cost | OF cost | OF ÷ ours | eff ours | eff OF | model A [range] |
|---|---|---|---|---|---|---|---|---|---|
| stock | 1 | 16.233 | 100.53 | 0.0706 | 0.503 | 7.12 | 1.00 | 1.00 | 6.52 [6.4–6.6] out |
| stock | 2 | 9.613 | 55.88 | 0.0418 | 0.279 | 6.68 | 0.84 | 0.90 | 6.69 [6.2–7.1] in |
| stock | 4 | 6.240 | 34.53 | 0.0272 | 0.173 | 6.36 | 0.65 | 0.73 | 6.93 [5.9–8.0] in |
| stock | 8 | 5.404 | 24.45 | 0.0235 | 0.122 | 5.20 | 0.38 | 0.51 | 7.38 [5.9–9.3] out |
| stock | 16 | 3.956 | 16.59 | 0.0172 | 0.083 | 4.82 | 0.26 | 0.38 | 7.38 [5.9–9.3] out |
| x4 | 1 | 64.658 | 480.58 | 0.2814 | 2.403 | 8.54 | 1.00 | 1.00 | 7.95 [7.8–8.1] out |
| x4 | 2 | 35.995 | 261.79 | 0.1566 | 1.309 | 8.36 | 0.90 | 0.92 | 8.36 [7.7–8.9] in |
| x4 | 4 | 21.449 | 156.56 | 0.0933 | 0.783 | 8.39 | 0.75 | 0.77 | 8.92 [7.7–10.3] in |
| x4 | 8 | 15.247 | 112.90 | 0.0664 | 0.565 | 8.51 | 0.53 | 0.53 | 9.88 [8.0–12.4] in |
| x4 | 16 | 8.647 | [56.16] | 0.0376 | [0.281] | [7.46] | 0.47 | [0.53] | 9.87 [8.0–12.4] n/a |
| x16 | 1 | 274.939 | 2371.47 | 1.1965 | 11.857 | 9.91 | 1.00 | 1.00 | 9.04 [8.8–9.3] out |
| x16 | 2 | 148.647 | 1305.29 | 0.6469 | 6.526 | 10.09 | 0.92 | 0.91 | 9.74 [9.0–10.4] in |
| x16 | 4 | 89.815 | 804.71 | 0.3909 | 4.024 | 10.29 | 0.77 | 0.74 | 10.63 [9.3–12.2] in |
| x16 | 8 | 67.437 | 657.65 | 0.2935 | 3.288 | 11.20 | 0.51 | 0.45 | 12.00 [9.9–14.9] in |
| x16 | 16 | 34.498 | 281.76 | 0.1501 | 1.409 | 9.38 | 0.50 | 0.53 | 11.99 [9.9–14.9] out (model B 9.56) |

**Predictions, model A** (`predict-s1.txt`): 8 of the 14 clean points fall in range.
- The np 1 point is out, above, at every size: host6's single core costs pimpleFoam more than modelled.
- Stock np 8 and 16 are out, below: ours' efficiency at the stock grid is 0.38 and 0.26.
- x16 np 16 is out, below. Model B's 9.56 was close.

**Registered probability predictions** (pre-registration items 1–10):

| # | prediction | outcome |
|---|---|---|
| 1 | headline x16 np 18 | not applicable (FAILED, excluded) |
| 2 | x16 np 1 in [8.6, 10.0] and above 8.31 | hit (9.91) |
| 3 | ours x16 np 1 in [250, 300] ms | hit (274.9); np 18 not applicable |
| 4 | OF x16 np 1 in [2000, 2500] ms | hit (2371); np 18 not applicable |
| 5 | t(16)/t(8) in [0.45, 0.65] for both codes at x16 | miss (ours 0.51, OF 0.43) |
| 6 | efficiency at np 18 | not applicable |
| 7a | spread ≤ 5 % before re-times | miss (main rounds: OF stock np 16 at 14.4 %; OF x4 up to 20.8 %; ours x4 up to 45.8 %) |
| 7b | spread ≤ 5 % after re-times | miss (ours x16 np 18 at 8.8 %, an excluded point; every card point ≤ 3.72 %) |
| 8 | a co-tenant re-time needed | hit |
| 9 | controls within ±3 % | hit (+0.75 %, +0.49 %) |
| 10 | card says CLAIMABLE | miss for the registered card. The cause was rule (b) on package 0's own heat at np 18, not the shared-node spread I expected |

**First read of the times.** Logged at 01:58:10 UTC 16 Dec. That was after your 01:42 decision message, and no step time had been read as a table before it. As I said at 01:41 UTC, h6check's verdict lines (which print each point's median) had been on my screen as each check ran, from 11:57 UTC 15 Dec. None of my messages to you carried a step time; I checked them all, and they give verdicts, clocks, temperatures and throttle counts only.

**Two corrections to the deviation text.** Both are in the notes.
- **The decision time.** Your message is stamped 01:42 UTC, but its text says "~02:10 UTC". Your in-text times ran 20–30 minutes ahead of the coord stamps (you call your 01:40 message "~02:00"). So the record says the decision was made at or before 01:42 UTC.
- **np 18's status.** Besides the FAILED np 18 points (x16 for both codes, x4 for both codes, OF x4's from 017), stock np 18 is excluded too, though it is CLEAN for both codes, because the decision covers every size. The record marks it excluded, not FAILED.

**Next:** I'll add the host6 row to the O-018 ledger and update the T-020 bullet in draft #32 with the same disclosures. Run B (np 16/18 with a cool-down) happens only if Aniruddh asks for it, under a new pre-registration that says these times were seen.
