# Reuse a cell's chemistry over several flow steps (rates, cold cells, factorised matrices)

- **Category:** 2 (algorithm; fewer operations)
- **Kind:** technique (`counterflow2d`)
- **Evidence level:** verified (our solver, GRI, 100x40 and 200x80)
- **Novelty:** established in spirit (tabulation and "skip the cold cells" switches do the same job); the rules below are our own. No literature search was done for this card
- **Status:** kept rates and the cold-cell rule **adopted** (A-076, #257); kept matrices **rejected** (A-075, #249)
- **Gain, clean timing** (record `2026-12-29-aniruddh-speedups-timing`, 200x80, 4 ranks, whole run, our solver against itself): cold cells 14.1 % less; kept matrices 0.9 % less

## Idea
In a flame most cells hardly change from one flow step to the next, but a stiff integration costs the same every time.
1. **Kept rates** (`keep_rate`): a cell's mean chemical rate is used again until its state, or its transport source times the step, has moved by more than one integration tolerance.
2. **Cold cells** (`keep_cold`, `cold`): below 800 K a cell may move by 16 tolerances. Little reacts there, but transport moves these cells all the time, so rule 1 alone keeps integrating them.
3. **Kept matrices** (`keep_lu`, rejected): use the factorised matrix $I/(\gamma h) - J$ again for up to 5 steps. A W-method keeps its order with any matrix.

## When it applies (preconditions)
- The error control is a tolerance, so "moved by less than a tolerance" has a meaning.
- Rule 2 needs a temperature below which the fuel cannot light. 800 K was chosen for methane. Fuels with cool flames need the test again.
- Rule 3 needs a factorisation that dominates the step, and cells that stay on the same rank.

## What we learnt
- **A rule on the rates instead of the temperature is a trap.** "The chemistry did little since the last integration" looked just as good in the flame, but delayed a slow ignition by up to 1 %: radicals that grow from almost nothing look quiet
  against an absolute tolerance. With a safe limit it saved 7 % of the chemistry steps, against 26 % for the temperature (record `a076-cold-cells`).
- **A uniform gas cannot test such rules.** There only the chemistry moves a cell. Use a mixing layer that lights by itself (`solvers/counterflow2d/tools/slow_ignition.py`).
- **Kept matrices:** 39 % of the steps reused one, but the time per cell and step fell by only 9 %, and packing and moving the matrices between ranks cost 1.0 of the 2.0 s saved. After rule 2 fewer steps can reuse one (22 %), and the version without
  them was as fast (41.5 against 42.0 s). One clean round on a lab PC with narrower vectors had shown 7 %. That wide vectors make the factorisation cheap enough is our reading, **not tested**.
- Measured savings of a kernel don't carry over to the run: count what moves with it.

## Costs and risks
- Results depend on rounding and on the number of ranks at the level of the tolerance (rms about 1e-4 in OH).
- Kept matrices: 5.6 kB more per cell.

## Used in our solvers
`solvers/counterflow2d/src/flow/solver.cpp` (`Solver::react`), documented in `src/flow/README.md`. The code for kept matrices is only on the branch `aniruddh/A-075-kept-factorisation`.

## See also
[group-similar-cells-chemistry](group-similar-cells-chemistry.md) (rejected), [chemistry-load-balancing](chemistry-load-balancing.md), [sparse-w-method-chemistry](sparse-w-method-chemistry.md).
