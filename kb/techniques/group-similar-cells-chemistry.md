# One chemistry integration for a group of similar cells

- **Category:** 2 (algorithm; fewer operations)
- **Kind:** technique, rejected for `counterflow2d`
- **Evidence level:** verified for our flame, as a count on saved chemistry inputs (record `o030-grouping`); no scheme was built
- **Novelty:** established in general (cell clustering and "multi-zone" chemistry; tabulation such as ISAT reuses results in the same spirit). No literature search was done for this card
- **Status:** rejected (2026-12-29): the bound is small once rates are kept between steps
- **Predicted gain:** at most about 13 % of a run with GRI on 200x80 at 4 ranks (6 of 45 s), before the cost of finding the groups

## Idea
Cells with nearly the same state and the same transport source follow nearly the same path. Integrate one of them and give its rates to the others.

## When it applies (preconditions)
- Many cells in nearly the same state **at the same time**, among those that still have to be integrated.
- No cheaper reuse in place. Our solver keeps a cell's rates until its state has moved (`keep_rate`). That already takes out the settled cells, which are the ones that resemble each other.

## Why not for our flame
Groups that are left, as a share of the cells the solver integrates (one tolerance in every species, enthalpy and source; mirror images of the symmetric case taken out first):

| mesh | 0.02 s | 0.05 s | 0.1 s | 0.2 s | 0.3 s |
|---|---|---|---|---|---|
| 100x40 | 92 % | 92 % | 71 % | 78 % | 88 % |
| 200x80 | 90 % | 71 % | 51 % | - | - |

About three quarters of the kernel's time falls in the first 0.1 s, where most cells are in a state of their own. Finer meshes have more similar neighbours (51 % against 71 % at 0.1 s), so the answer may change there.

## Costs and risks
- Finding groups in 54 dimensions, across ranks if the answer must not depend on their number.
- Giving a cell the rates of another one breaks the element balance unless it is corrected.

## How to measure it in our code
`save_chemistry = 1` writes the inputs; the script is in the record. Worth repeating for 400x160 or finer, or for a flame that stays unsteady.

## Used in our solvers
No. Used instead: kept rates (`keep_rate`), and under test kept matrices (`keep_lu`, A-075) and cold cells (`keep_cold`, A-076).
