_Updated: 2026-12-29 14:24 UTC_

## Now (29 Dec, 14:30 UTC)
- **Merged:** #245 (projection), #246, #247 (two stages), #248 (ADR row).
- **#249 draft:** A-075 kept matrices. Leaves draft when the clean series shows >= 5 % (200x80, 4 ranks, three runs).
- **Ready, not pushed as PR:** `aniruddh/A-076-quiet-cells` (cells below 800 K keep rates up to 16 times longer; orch accepted it on condition of 5 %), `aniruddh/A-077-on-quiet` (32-bit transport; replaces `aniruddh/A-077-transport-32bit`). Both stacked on A-075. One PR each, in this order; no second threshold after the timing.
- **Clean series:** lab-4 job `618-X-series-m4.sh`, output `results/spd618/` (`others.txt` = CPU used by others per run). Waits for load < 1; another user is working on lab-2 and lab-4 since 14:11 UTC.
- **Accuracy of the whole set is done:** record `a077-transport-32bit` (gated <= 2.6e-4, limit 1e-3).

## Reference (O-022)
- GRI 400x160 with maxCo 0.1 has 0.1 s: u of OH is 5.9e-3, above b/2 = 5e-3; everything else inside. **Goes to Aniruddh with both runs** once host6's `G4-lin-co005-co01` has passed 0.1 s.
- lab-2 job 659 continues to 0.2 s when the machine is quiet. Run at maxCo 0.2 on lab-4 finished (0.5 s): usable only where it agrees with the new run (0.2 or 0.3 s), difference added to u.
- host6: TDAC as shipped on 200x80 (`o023sp/tdac200`), CPUs 8, 9, 28, 29.

## Next
1. Series -> record `speedups-timing` -> #249, then A-076, A-077, then the ADR-0011 row for them (protected, separate PR).
2. Freeze (`DECISION:` line with the commit), then hold-out, then timing (#244).
3. #226 (ADR-0010): GRI reference section, species counts with TDAC on 200x80, then out of draft.
4. A-079 after the freeze. Load log of host6: summary from 31 Dec.

## Know
- A uniform gas cannot test a rule for skipping chemistry. Use `solvers/counterflow2d/tools/slow_ignition.py` (on the A-076 branch).
- On 400x160 our own state at 0.1 s depends on the exact time steps by about 2e-3.
- d1 and lab-3 are stopped by their board sensors; only Aniruddh clears that.
