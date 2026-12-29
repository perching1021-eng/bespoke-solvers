# Fewer pressure iterations: start from old solutions, and stop at an absolute level

- **Category:** 2 (linear solvers)
- **Kind:** technique
- **Evidence level:** claimed (search summaries and abstracts; the papers were not read in full, nothing measured here)
- **Novelty:** established (projection onto old solutions, PETSc has it); the absolute stop is ordinary practice
- **Status:** idea, for `counterflow2d`
- **Predicted gain:** each iteration saved removes 1/7.9 of the pressure solve: its 4 all-to-alls and 3 all-reduces. On one PC that is small: pressure is 2.3 s of 53.4 s on 200x80 with 4 ranks (`o031-transport`), so the bound is 4 % there.
  Beyond one node the all-to-alls dominate the projected step (A-078, PROJECTED), so the gain there is nearly proportional to the iterations saved.

## Idea
The solver finds the pressure *correction* $x$ of each step by conjugate gradients from $x_0=0$ until $\|r\| \le 10^{-3}\,\|f\|$. Two independent changes:
1. **Start from old solutions.** Keep the last $m$ solutions and start from their combination that is closest to the new one in the energy norm [1]. The operator changes a little each step here ($1/\rho$), so the kept products
   must be computed again or accepted as approximate; the iteration then corrects them. Polynomial extrapolation in time, with a stabilised fit, is reported as competitive at about half the storage [2].
2. **Stop at an absolute level.** The tolerance is relative to $f$, which goes to zero as the flame settles. So a settled flame probably pays as many iterations for a correction that no longer matters. Stop at
   $\|r\| \le \max(10^{-3}\|f\|,\ \epsilon)$ with $\epsilon$ tied to an error that is allowed in the velocity divergence.

## When it applies (preconditions)
- Many similar solves in a row, and an iteration that costs much more than a few vector operations. True at scale: 4 all-to-alls over all ranks per iteration.
- For 1: the new solution must resemble the old ones. In channel395 it did **not** ([warm-start-pressure-correction](warm-start-pressure-correction.md), rejected): the corrections decorrelated within a step. This flame is laminar and settles, so the prior is better, but it has to be measured.

## Costs and risks
- 1 needs 2m fields and one extra all-reduce per solve (all products together).
- 2 lets the mass error grow if $\epsilon$ is too large. The mass and element totals (limit 0.2 %) are the check. It must not use the time or any knowledge of when the flame settles.
- Neither removes the all-to-all. For thousands of ranks the preconditioner has to change (multigrid, as ADR-0011 says for scale). A combination of kept solutions helps that solver as well.

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| PETSc | `KSPGUESSFISCHER` (manual page) | Fischer's two methods and one without orthogonalisation |

Also seen, not chosen: pipelined and s-step conjugate gradients [3]. They hide or merge the all-reduces, which are the smaller part here; the all-to-alls remain.

## How to measure it in our code
1. From existing logs: `its` against time. If the settled part takes as many iterations as the start, change 2 has something to save.
2. For change 1, before writing any solver code: print $\|f - A x_0\| / \|f\|$ for the last solution and for the best combination of the last 2 to 4. One iteration reduces the residual by about 0.42
   ($10^{-3}$ in 7.9 iterations), so a guess is worth $\log(\text{ratio})/\log(0.42)$ iterations. Below two iterations it is not worth the memory.

## References
1. P. F. Fischer, Projection techniques for iterative solution of Ax = b with successive right-hand sides, Comput. Methods Appl. Mech. Eng. 163 (1998); report at <https://ntrs.nasa.gov/citations/19940020363>.
2. Initial guesses for sequences of linear systems in a GPU-accelerated incompressible flow solver, arXiv 2009.10863 (2020), <https://arxiv.org/abs/2009.10863>.
3. Cools et al., deep pipelined conjugate gradients, arXiv 1905.06850 (2019), <https://arxiv.org/abs/1905.06850>.
