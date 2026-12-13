_Updated: 2026-12-13 16:08 UTC (aniruddh)_

## Now (overnight plan, Aniruddh via orch; STOP 01:30 UTC)
- **O-020 (lab priority):** D1 approved by orch at 15:49 and queued 15:52 (d1 391, lab-2 392, lab-4 393).
  - Base runs done. Window dt 0.229 / 0.221 / 0.193, against a prediction of 0.187: the CFL is not x-limited (A-priori split x 0.49 / y 0.31 / z 0.20, record `mas-cfl-apriori-c1`).
  - Refined 90x76x72 runs end around 16:25.
  - Evaluate with `python3 results/o020/eval_o020.py D1 results/o020/fetch o020-n030 o020-n029 o020-n031`, after fetching `D1-395b`/`D1-395r` profiles and run.json from each host's `results/o020-n0xx/`. The evaluator is validated: it reproduces R4/R5.
  - **D0 (nx 50)** is pre-registered (message to orch, 15:54; `results/o020/prereg-d0.md`). Run it ONLY if D1's verdict is removed/reduced: copy jobs 402/403/404 (`results/o020/jobs/`) into each host's `results/queue/pending/`. `o020d0.inc` is already shipped.
  - The result is a run record plus a verdict table. No card, spec or headline change.
- **Probes waiting for the lab after O-020** (pre-registered in their task bodies; bundles and includes shipped to all hosts):
  - **A-049** division-free momentum (`momentum.reciprocal`, branch 3ce2381). Job 407 on lab-4: check and ABBA timing. If `momentum` is ≥ 25 % lower, run 408/409/410 (accuracy, 3 realisations; `results/a049/jobs/`) and judge by A-044's rule.
  - **A-048** AMD (branch 50004b4, C 0.3). 405 is the check, 406 the C2-pair probe (`results/a048/jobs/`). Kill rule in the task.
- **Done today, after the v10 OK:**
  - A-045 rejected: step −18.2 %, but Re_τ −5.2 (`a045-skip-stage-projection`).
  - Ledger #148 merged: v10 §4 with "A-038 not credited", C1 4-of-5 wording, A-043 row, §3 kills.
  - T-020 #32 updated (v10, 4 of 5).
  - Mean-advection a priori recorded (`mas-cfl-apriori-c1`).

## Morning handoff needs (01:30 UTC)
- v10's rows; O-020's verdict table; what merged (#140–#148).
- Shortlist top 5; the probe table: A-044 killed, A-047 killed, A-045 rejected, A-049 and A-048 pending.
- Open items: O-002, the asynchrony decision, and O-020's outcome for the headline.

## Hosts and queues
- d1 = host, lab-2 = host2, lab-4 = host4 (`results/remote.txt`).
- The queue runs `results/queue/pending/` in name order. Logs are in `results/queue/logs/<job>.log` and `.rc`.
