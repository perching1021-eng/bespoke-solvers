_Updated: 2027-01-01 19:21 UTC_

## Now
- **The timing is running** on host6, package 1, since 03:35:16 UTC, 31 December: GRI. **Rounds one and two are complete** (13 h each; PRELIMINARY times sent to orch), round three is running, it ends about 23:30 UTC on 1 January, because the filter refused two TDAC runs on 1 rank; end of the GRI series about 04:30 UTC on 2 January, of all timing on the evening of 3 January. After round three: table with the spread per point (`results/ops/spread.py`). Plan and harness at cf4ff50c, solver 08a2fbcc. **Nothing of ours may compute on host6 meanwhile, on either package.** Look with `results/ops/on.sh host6 results/ops/peek.sh`, rarely; do not use `tick.sh` (it polls) while the series runs.
- Output on host6: `results/time/gri/`, `gri.out`, `gri-cool.log`; a table of all times: `python3 -I rounds.py ../time/gri ../time/gri-cool.log` in `results/timekit` (PRELIMINARY, times only).
- **Human decision, 31 December, 20:01 UTC:** ours without reuse of chemistry counts by its slowest run, its spread is shown and fails nothing (it was 110.23 and 97.75 s at 8 ranks, cause not known). #280 is merged.
- **Two points are over their spread limit for good:** the one above, and ours with headline settings on 100x40 at 8 ranks (5.21, 5.08, 4.73 s). Same symptom: one rank slow in scalars and chemistry kernel, 3 of 9 runs at 8 ranks. orch has put the second one to Aniruddh too. Test after the campaign: `results/ops/slowrank.sh`.
- GRI: 12 of 12 entries pass at 0.2, 0.3 and 0.5 s (record `2026-12-31-aniruddh-gri-0p5s`).
- **Human decision, 31 December, 04:51 UTC: accuracy is judged from 0.2 s on; 0.1 s is shown and gates nothing.** #275 (spec, scorer, ADR-0010, pre-registration note) is merged (5629295f). No new references at 0.1 s: `newref.sh` is not needed any more.
- Step 0 of the GRI hold-out is settled by the same decision: maxCo 0.05 holds.

## Next
- After each further round: the table to orch, times only, **no ratio, no speed-up**. Nobody changes a rule, a limit or the plan because of a time.
- Then `NAME=one` with `go.sh`, then `after.py` (light tuning, plain GRI).
- Load log of host6: summary of two days sent on 31 December (no busy hour). It goes on until the timing is over; then a second look, and stop it.
- After the timing (steps in `results/ops/new-spec.txt`, helper scripts already adapted locally): copy the merged scorer, spec and `accuracy.py` to host6 (`scored/acc4/kit`, `timekit`); references of the GRI hold-out (`hold1.sh`, `deltaT` 1e-7), their u declared final in the log, our hold-out run once, scorecards. Then one timing series of #267 and #276 against main on 1, 2, 4, 8 ranks before their merge (orch, 31 December), then why one rank was slow in that run (ten short runs at 8 ranks, scalars per rank, the same with huge pages), then A-079, A-080.

## Things the other agent should know
- Frozen: nothing under `solvers/counterflow2d` goes to main that changes a result or a time, until the scorecards are done.
- host6 disk: 7.4 GiB free, stop at 5 GiB. Nothing there is deleted. The hold-out references need `ZIP=1` (#281, merged); copy it to host6 only after the last timed run and rehearse it with v2606.
- Report: #265, draft, current up to 0.5 s.
