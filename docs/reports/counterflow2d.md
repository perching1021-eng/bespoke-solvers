# `counterflow2d`: accuracy, speed and what we may claim (O-022, O-023, O-027)

**DRAFT, started 2026-12-29, before any timed run.** There is no speed-up in this report yet, and none may be quoted from it until a scorecard says CLAIMABLE. Empty places are marked _open_.

## The question
How much faster than OpenFOAM can a solver be that is written for one flame only? The flame is OpenFOAM's tutorial `counterFlowFlame2D`: methane from the left, air from the right, 20 mm apart, 0.1 m/s each, from ignition to the settled flame in 0.5 s. Two versions: one overall reaction, and GRI-Mech 3.0 (53 species, 325 reactions), the headline.
Baseline: OpenFOAM v2606 as shipped, for GRI with its own acceleration by tabulation (TDAC).

## How it is judged
ADR-0010 fixes the rules, written before the scored runs. In short: at 0.1, 0.2, 0.3 and 0.5 s, our error plus the uncertainty $u$ of the reference must be below OpenFOAM's error and below a fixed cap, for every gated quantity. The reference is OpenFOAM itself on 400x160 with smaller steps, chemistry balanced with transport and tight linear solvers.
The reference counts only while $u$ is small: at most a quarter of the cap, and half of the cap at 0.1 s. **The half at 0.1 s is Aniruddh's decision of 2026-12-29, made after the data at 0.1 s had been seen, and it makes passing easier,** as does leaving OH and CO unscored there (below). The caps themselves did not move, and $u$ counts in full against us.
On top come a finer mesh, a hold-out at twice the inlet speed, and limits on mass and element totals. The solver was frozen at 08a2fbcc on 2026-12-29, 19:15 UTC; the first run on each mesh counts.

## State

| | GRI, 200x80 (headline) | one reaction, 400x160 |
|---|---|---|
| accuracy at 0.1 s | all scored entries pass; OH and CO are shown and not scored | **missed: flame position** |
| accuracy at 0.2, 0.3, 0.5 s | _open: reference still running_ | all entries pass |
| finer mesh | passes at 0.1 s, later times _open_ | **missed: peak $T$ at 0.1 s** |
| mass error, scored and finer mesh | 0.170 %, 0.095 %: passes | 0.097 %, 0.132 %: **missed**, it must fall |
| largest error of an element's total | 0.174 % (N): passes | 0.091 % (N): passes |
| hold-out at 0.2 m/s | _open_ | _open_ |
| timing | _open_ | _open_ |
| scorecard | _open_ | **NOT CLAIMABLE** |

Record: `2026-12-29-aniruddh-scored-accuracy-08a2fbcc`, with every entry.

## One reaction: three misses, no claim
The rules and the solver were left as they are, and nothing was run again.
1. **Flame position at 0.1 s.** Ours is off by 0.0135 mm and $u$ is 0.010 mm; OpenFOAM is off by 0.0138 mm. The tutorial's flame passes closest to the right place near 0.1 s; at 0.05 s it is off by 0.20 mm, and the same tutorial on 200x80 by 0.19 mm at 0.1 s. Our error alone uses up the bar, so a better reference would not help.
2. **Peak $T$ at 0.1 s on 800x320.** Its error grows from 1.06e-3 to 1.55e-3, by more than $u$ (3.9e-4).
3. **Mass on 800x320.** The first time step is 1e-6 s on every mesh. Its mass error grows as the mesh gets finer (2.2e-4 on 100x40 to 1.9e-3 on 1600x640) and is the largest of the run on 800x320. This is a weakness of our solver on fine meshes. Task A-081.

From 0.2 s on, all entries pass with at most 30 % of the bar.

## GRI: what is weak in the result so far
- **At 0.1 s our error does not fall with the mesh:** $T$ 1.8e-3 on 200x80 and 2.6e-3 on 400x160. The growth is within $u$, so the refinement rule holds, but it is no convergence. In the first 10 ms gas flows back in through the outlets, and neither code converges with the mesh there.
- **OH and CO at 0.1 s are not scored** (Aniruddh, 2026-12-29, after the data had been seen; it makes passing easier). The reference is too uncertain there. Ours + $u$ would be 1.5e-2 and 1.1e-2, above the cap of 1e-2.
- **Trace species:** at 0.1 s, 12 of 52 are off by more than 1 % of their range and none by more than 10 %. The TDAC tutorial: 52 and 18.
- Chemistry is reused between steps. Without reuse the gated errors change by at most 1e-4 at 0.1 s. The time without reuse is measured as well.

## Speed
_Open._ Rules: `counterflow2d-timing-preregistration.md` (PR #244). To be reported: all times, both codes' errors, discarded runs, strong scaling on one node, plain GRI and a lightly tuned OpenFOAM next to the baseline.

## Many nodes
Only projected, see [`counterflow2d-projection.md`](counterflow2d-projection.md): 200x80 is work for one node.

## What the comparison does not say
- OpenFOAM is a general code, run as shipped at its own time step. At that step its settled one-reaction flame is about 100 K too cold (O-022). Part of any speed-up comes from what OpenFOAM can do and ours cannot.
- Faster chemistry add-ons for OpenFOAM exist (DLBFoam, for example) and are not compared.
- Our solver works for this flame only.
