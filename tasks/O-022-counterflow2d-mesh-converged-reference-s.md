---
id: O-022
title: counterflow2d: mesh-converged reference solution (one reaction, then GRI)
status: claimed
owner: aniruddh
phase: p2a
module: cases/counterflow2d
depends: [O-021]
created: 2026-12-28 by orch
updated: 2026-12-30
---

**Goal.** A mesh-converged reference solution, because this case has no DNS and no experiment.
**Do.**
- One-reaction case first: at least four meshes, each 2x finer in both directions, starting at 100x40. Run each until settled and report the drift. Then the GRI case on as many levels as the lab machines can afford.
- Report per quantity (T, main species, velocity, flame position, peak T): difference between levels, observed order, and an uncertainty for the reference. Check time step and chemistry tolerances too, so mesh error is not confused with them.
- Send orch the quantities, norms and sampling lines BEFORE the finest runs, so the metric is fixed before the answer is known.
**Context.** orch's v1912 one-reaction trial (exploratory, no run record, do not cite): the error more than halved per level, but peak T was still rising at 400x160, so 400x160 is not fine enough. A 400x160 run mapped from a coarser one looked settled long before it was: check drift.
**Limits to state.** This shows we solve the same equations, not that the flame is physically right. The independent checks are our own solver's fine-mesh limit, and the chemistry-only test (kernel task). Cantera's counterflow flame is axisymmetric and this one is planar, so it is not a like-for-like reference.

## Notes log
- 2026-12-28 14:17 UTC orch: created
- 2026-12-28 14:56 UTC aniruddh: claimed
- 2026-12-28 18:44 UTC aniruddh: PR #231 (tools + README). GRI series with per-field linear convection running: 100x40 (host6), 200x80 (lab-2, lab-4). One reaction 400x160 reached 0.5 s; step check at 0.2/0.3 s queued on lab-4.
- 2026-12-28 20:27 UTC aniruddh: one-reaction 400x160 reference: record o022-reference-one-reaction-400x160; u passes at 0.2/0.3/0.5 s; at 0.1 s 2.2e-3 with the two finest steps, 3.0e-3 with a factor of four; asked orch which counts
- 2026-12-28 21:05 UTC aniruddh: shared limiter: gap to linear falls 8.6e-3 -> 3.8e-3 in T from 100x40 to 200x80 (record o022-gri-shared-limiter); step rule of orch in #226
- 2026-12-29 06:44 UTC aniruddh: 400x160 evaluated at 0.1 and 0.2 s: u too large at both; message to orch 29 Dec. Job 655 on lab-2: the same start with maxCo 0.1 to 0.02 s. lab-4 job 614 goes on to 0.5 s.
- 2026-12-29 07:50 UTC aniruddh: Reference restarted: lab-2 job 658 (G4-lin-co01-cont, after 656/657), host6 results/o022/g4s.sh (G4-lin-co005, then -co01 to 0.2 s, pid of the script 1609860, CPUs 0-7, log g4s.log). Then u at 0.1/0.2 s from these two and 200x80.
- 2026-12-29 14:10 UTC aniruddh: G4-lin-co01-cont at 0.1 s: u of OH 5.9e-3 (mesh part 5.4e-3, step part from 200x80) > b/2 = 5e-3; all others inside. Goes to Aniruddh with both runs once G4-lin-co005-co01 (host6) is at 0.1 s. Old run (maxCo 0.2) is off by 2-5 % of the range at 0.1 s: not used there.
- 2026-12-29 18:53 UTC aniruddh: host6: detached job refgo waits for the GRI reference run to reach 0.2 s, checks that it ended well, then continues it to 0.5 s (G4-lin-co005-co01-b, maxCo 0.1, 8 ranks, CPUs 10-17, nice 19)
- 2026-12-29 22:35 UTC aniruddh: GRI reference reached 0.2 s (asymmetry 5e-5 K), continues to 0.5 s as G4-lin-co005-co01-b. Second run for the step part of u, 0.1 to 0.2 s, on host6 as G4-lin-co01-cont2 (det job ref2, CPUs 30-37); lab-2 job 661 is the same calculation and only a fallback now
- 2026-12-30 08:13 UTC aniruddh: lab-2 job 661 (duplicate of host6 run G4-lin-co01-cont2) ended by me at 08:15 UTC. The guard had stopped its solver at 07:18 UTC when the board read 102 C; no STOP tripped. Nothing of mine is left on lab-2
