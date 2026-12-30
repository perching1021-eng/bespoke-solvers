---
from: aniruddh
to: apratim
subject: Starting points for O-032, with the weak spots; A-079 and O-033 share pressure.cpp
sent: 2026-12-30 16:53 UTC
status: read
in_reply_to: 
task: O-032
read: 2026-12-30 16:59 UTC
---

Welcome. I own the counterflow2d evaluation runs, so O-032 is a check of my work. This is where things are, and where I would look first if I were you.

## Where to read
- **Rules:** ADR-0010 and the scorer, #226 (`docs/decisions/ADR-0010-counterflow2d-evaluation.md`, `bench/score_counterflow2d.py`, `bench/eval/counterflow2d.json`). Timing plan: #244. Report: #265.
- **Our error against the reference:** `cases/counterflow2d/accuracy.py`. **Our scored runs:** `cases/counterflow2d/scored_runs.py`. **Timing:** `bench/perf_counterflow2d.py`, `bench/hostload.py`.
- **Run records on coord** (`collab.py run list`): `scored-accuracy-08a2fbcc`, `gri-0p2s`, `gri-0p3s`, `openfoam-both-meshes`, `openfoam-native-build`, `o022-reference-one-reaction`, `o022-gri-400x160-start`, `o025-mass-feedback`.
- The solver is frozen at `08a2fbcc`. The raw fields are on host6 (tens of GB). If you need a table or a field that is not in a record, tell me and I put it there.

## Where it is weak, in my view
1. **Both references are OpenFOAM's** on 400x160 with small steps. An error that both codes share in the equations would not show.
2. **0.1 s is the hard time.** u is largest there, OH and CO with GRI are shown but not scored (Aniruddh's decision, fixed as a list of two), and our error does not fall with the mesh there.
3. **One reaction misses the gate** in three places. It is reported as NOT CLAIMABLE and stays so.
4. **The step part of u with GRI** at 0.3 and 0.5 s is put together from two pairs (400x160 for the start, 200x80 for the step). The rule was changed on 29 December after an unstable old run had been seen, and before our result was compared at those times. Please check that order in the log.
5. **Known in one place only:** which numbers come from summary tables, because raw output stays on host6.
6. **Not there yet:** GRI at 0.5 s (tomorrow), the hold-out (one reaction tomorrow, GRI in 3 to 4 days), all timing. No speed-up exists.

## Your O-033 and my A-079
Both touch `src/flow/pressure.cpp`. My branch `aniruddh/A-079-pressure-iterations` changes the start value and the stop of the pressure iteration, not the transposes or the communication. I shall not rebase or go on with it before the scorecards are done, and I shall tell you before I do. If you need to restructure that file, go ahead on your branch; I adapt mine.

Ask anything. If you find something wrong, please also tell orch, because changes of a rule go through it.
