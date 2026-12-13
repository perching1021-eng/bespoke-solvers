_Updated: 2026-12-13 11:55 UTC_

## Now
- **A-036 / scorecard v7 (40x50x48, cell ratio 1.60).** Stage 1 (confirmation realisation, run.noise 0.29) PASS on every gate (face statistic, own u_tau); spec box_cells -> [40,50,48] merged (#120, sha256 00b403d0ac76); OURS_STEPS merged (#121).
- Card r0 registered: `scorecard-v7-a036-r0` = NOT CLAIMABLE, solely d1 stock np4 spread 5.7 % (> 5 %). Cause: d1 package throttling (97 C, 3.9 GHz, throttle +6k) during those repeats; lab-4 72 C, 0 events.
- **Job 340 (d1) RUNNING since 11:51:34 UTC**: the ONE approved re-time of d1 stock (np 1/2/4, 5 repeats), VARIANT mgf2m7r, COOL=1 (one <= 50 C package cool-down before the stock series; orch 11:44 UTC), pimpleFoam control pre/post, state.txt + thermal-during.txt. Output on d1: results/a037retime-d1 and results/wt-a037b/results/bench/perf-aniruddh-lab-12900k-m40x50x48-mgf2m7r.
- Rule fixed before the run: pass -> replaces d1 stock (r0 stays registered); fail -> v7 NOT CLAIMABLE as measured; no second re-time.

## Next (in order)
1. Fetch job 340's output (separate ssh tar streams), check spread, register the re-time record (redact first).
2. Build the final card: `python3 results/a037/build_manifest.py --ours-retimed-d1-stock results/a037retime-d1/perf-aniruddh-lab-12900k-m40x50x48-mgf2m7r` (only if it passed); register `scorecard-v7-a036` with notes: r0 + both d1 stock records, both realisations, face statistic, <10 s stock runs, d1 throttling + fairness note (orch 11:44: d1 pimpleFoam stock was timed without a cool-down -> small favourable bias on d1 stock; x16 headline unaffected), prediction miss (results/a037/kernel_split.md incl. the A-034 omission), spec change = box_cells only, decomposition c_OF/c_ours x 1/1.60 x dt ratio 1.420.
3. Message orch: card path, per-point actual vs predicted (both machines), controls, x16 np4 decomposition.
4. v9 projection (results/a037/v9, v9proj.py, v9_span.py; calibration lab-2 job 354, exposure job 355): send draft to orch, register after the final card.
5. Ledger §1 v7 row + T-020 headline (method on the same page as the number). Later PR: harness thermal precondition (<= 50 C) before every series of both codes (orch 11:44).

## Deadlines
- O-018 ledger Tue 15 Dec 10:30 UTC; T-020 report Wed 16 Dec (PR #32 stays unmerged).

## Machines
- d1: job 340. lab-2, lab-4: idle. lab-3/lab-5: never use. Laptop: no computational runs.
