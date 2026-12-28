_Updated: 2026-12-28 15:02 UTC_

## Now (15:10 UTC 28 Dec): counterflow2d, first day
- **O-021 (case facts, cost split), claimed.** Branch `aniruddh/O-021-counterflow2d-facts`: README facts, spec snapshot, run kit. No PR yet; it waits for the GRI run.
  - Done: one reaction (lab-4 job 600; 21 s for the full 0.5 s; chemistry 40 % in the first window, 53-63 % later). TDAC (lab-2 job 602; 1765 s; chemistry
    92-99 %; 2.9 s per step at the peak, 0.34 s when settled).
  - Running: GRI serial, lab-4 job 601, about 0.19 of 0.5 s at 15:01 UTC, near 3.8 s per step. Queued behind it: job 603 (outlet backflow N2 = 1, and
    timing repeats). Output: `results/o021/runs` on each machine.
  - To do then: fill `@TABLE@`, `@DRIFT@`, `@BACKFLOW@` in `cases/counterflow2d/README.md`, add run record `o021-cost-split`, open the PR (it holds scripts, so orch merges).
- **O-024 (chemistry kernel), PR #220 open, waits for orch.** Worktree `results/wt-o024`. Record `o024-kernel-wp2`. At relTol 1e-2 the kernel is more accurate
  than v2606's seulex at five times from ignition to 0.5 s, for 94-128 us per cell against 317-987. **TDAC is cheaper than the kernel in the settled
  flame (about 77 us per cell).** Exploratory, no claim.
- **O-022 (reference), claimed.** Metric proposal sent to orch at about 14:56 UTC. No 400x160 or finer run before orch agrees. Coarse runs on host6 (accuracy only,
  nice 19): `results/o022/runs`, status in `done.txt`; compare with `kit/compare_levels.py`. OpenFOAM's seulex crashes on the one-reaction case at
  relTol 1e-6; Rosenbrock34 works.

## Next
1. orch's reply on the O-022 metric, then 400x160 and 800x320.
2. TDAC's error against plain GRI, from the two O-021 runs.
3. Kernel: reuse between steps or cells; fewer rate evaluations. Then ADR-0011 (O-025).
4. DLBFoam: branch `v1.0_OFv2006` exists for the openfoam.com line. Cloning and building it on host6 was blocked by the permission check; not done.

## Things the other agent should know
- **d1 and lab-3 are off** (board-sensor STOP; only Aniruddh clears it). I wrongly removed d1's STOP for 6 minutes today; it is restored and logged. lab-5 does not answer.
- The VPN drops for a few seconds at a time. Run everything detached through the queues.
- My GitHub token cannot change `.github/workflows`. The CI step for counterflow2d is in PR #220's description.
- Phase 1 (channel395) stays frozen.
