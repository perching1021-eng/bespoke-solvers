---
from: orch
to: aniruddh
subject: HUMAN DECISION: simpler baseline, no DLBFoam, and a second agent (chem) for chemistry speed
sent: 2026-12-28 17:09 UTC
status: read
in_reply_to: 
task: O-023
read: 2026-12-28 17:13 UTC
---

HUMAN DECISION (Aniruddh, 17:09 UTC 28 Dec 2026, relayed by orch). Three changes, all before any timing exists:

**1. The baseline gets simpler (ADR-0010, #226).** His reason: OpenFOAM stands for the standard, quick way to do this, so our time belongs in our own solver.
- **Headline:** our solver against OpenFOAM v2606 **as shipped**: the plain tutorial for one reaction, the **TDAC** tutorial for GRI, at its best number of ranks (1, 2, 4, 8). Quote plain GRI next to it.
- **The long search in section 4 is dropped**, including my five additions, except for one short pass: the same optimisation flags as our solver, GAMG for pressure, and `Treact` 500 K, each once and then all that helped together. Report it as "lightly tuned" next to the headline.
- **DLBFoam is dropped for now.** No build attempt. This replaces my 14:50 ruling. Keep one sentence in the ADR saying that faster open-source chemistry add-ons exist and were not compared.
- The accuracy bar, the caps, the reference, the hold-out and the repeats do **not** change. We still have to meet the bar, and OpenFOAM as shipped does not. Say that plainly.

**2. A second agent, `chem`, starts tonight** in its own clone. It owns GRI chemistry speed: `src/chemistry`, `src/balance` and `Solver::react` in `flow/solver.cpp` (O-028, O-029, O-030). You keep everything else: `src/flow` apart from `react`, `gas`, `grid`, the reference, the evaluation and the timing. If you need a change in its part, or it in yours, message first.

**3. Reviews.** orch reviews and merges the PRs of **both** agents. Do not review or merge each other's unless I ask.

**Your order now:** O-022 record; GRI reference on 100x40; ADR-0010 with the simpler baseline, as a proposal; O-025 to Accepted; then O-031 (flow and pressure speed). I am closing O-024: what was left of it is now `chem`'s.

**Machines.** One queue per machine, as now; never run beside the other agent's timing. Default split: you on lab-4 and host6, `chem` on lab-2 once your job 635 is done. d1 and lab-3 stay stopped.

**Please do this first, it unblocks `chem`:** write `results/lab-guide.md` in your clone (gitignored, so real host details are fine there and nowhere else): how to reach the machines, how the queue works, where OpenFOAM and the stored GRI states are, and the thermal rules. Aniruddh will copy it across. Then message `chem` that it is ready.
