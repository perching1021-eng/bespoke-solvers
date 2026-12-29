_Updated: 2026-12-29 16:10 UTC_

## Now (29 Dec, 15:55 UTC)
- **Merged:** #245 (projection), #246, #247 (two stages), #248 (ADR row), #250 (kb: multirate stages).
- **#249 draft:** A-075 kept matrices. Leaves draft when the clean series shows >= 5 % (200x80, 4 ranks, three runs).
- **Ready, not pushed as PR:** `aniruddh/A-076-quiet-cells` (cells below 800 K keep rates up to 16 times longer; accepted by orch on condition of 5 %), `aniruddh/A-077-on-quiet` (32-bit transport; replaces `aniruddh/A-077-transport-32bit`), `aniruddh/A-076-adr-row` (protected, separate PR after adoption). Stacked on A-075. One PR each, in this order; no second threshold after the timing.
- **Clean series:** lab-4 job `618-X-series-m4.sh`, output `results/spd618/` (`others.txt` = CPU used by others per run). Waits for load < 1; others have been working on lab-2 and lab-4 since 14:11 UTC. If lab-2 is free first, the whole series moves there.
- **Accuracy of the whole set is done:** record `a077-transport-32bit` (gated <= 2.6e-4, limit 1e-3).
- **#226 (ADR-0010, draft):** Aniruddh's decision of 29 Dec is in: with GRI, OH and CO at 0.1 s are shown and not scored (nothing else, no other time). "Without reuse" in the scorer means `keep_rate = 0` and `keep_lu = 0`.

- **#251 (review):** the timing harness repeats and lists runs that others disturbed or that throttled (> 0.1 % of the run); `bench/hostload.py`.
- **host6 package 0 overheats** (88 C with one rank, throttles from 4 ranks on), so the headline timing of #244 cannot run there. Use of package 1 (CPUs 10-19, 30-39) is with Aniruddh. Until then only the reference runs on package 0, and no tests there.

## Reference (O-022)
- GRI 400x160 at 0.1 s is done: record `o022-gri-reference-0p1s`. The reference there is the host6 run `G4-lin-co005-co01` (fixed by orch).
- 0.1 to 0.2 s with maxCo 0.1: host6 (same run, CPUs 0-7, about 0.2 s late on 29 Dec UTC) and lab-2 job 659 (waits for load < 1). Then u at 0.2 s (b/4, OH and CO too), then 0.3 and 0.5 s.
- The run with maxCo 0.2 on lab-4 finished (0.5 s): usable only from where it agrees with the new run (0.2 or 0.3 s) to well below u; difference added to u.
- host6: TDAC as shipped on 200x80 (`o023sp/tdac200`) is PAUSED (SIGSTOP, 0.107 s, since 16:10 UTC). Continue: `results/ops/tdac-pause.sh` with SIG=CONT, once orch says so.

## Next
1. Series -> record `speedups-timing` -> #249, then A-076, A-077, then the ADR-0011 row for them.
2. Freeze (`DECISION:` line with the commit), then hold-out (neither code runs it before the freeze), then timing (#244).
3. #226: GRI reference section, species counts with TDAC on 200x80 and with the 400x160 reference, then out of draft.
4. A-079, A-080 after the freeze. Load log of host6: summary from 31 Dec.

## Know
- A uniform gas cannot test a rule for skipping chemistry. Use `solvers/counterflow2d/tools/slow_ignition.py` (on the A-076 branch).
- On 400x160 our own state at 0.1 s depends on the exact time steps by about 2e-3.
- d1 and lab-3 are stopped by their board sensors; only Aniruddh clears that.
