# Conjugate gradients on x lines instead of on blocks

- **Category:** 2 (linear solvers), 5 (communication)
- **Kind:** technique
- **Evidence level:** counts derived on paper; times PROJECTED with `bench/model`; nothing built
- **Novelty:** our idea for this solver. Keeping the unknowns in a transform's own layout is ordinary practice ([y-pencil-home-layout](y-pencil-home-layout.md))
- **Status:** idea, for `counterflow2d`; not worth building now
- **Predicted gain:** 2 to 6 % of a step between 16 and 128 ranks (PROJECTED), less with fewer iterations

## Idea
The preconditioner of the pressure solve transforms along $x$, so it needs whole $x$ lines. With row and column exchanges (O-033, PR 267) each iteration goes
block → $x$ lines → block of modes → $y$ lines → block of modes → $x$ lines → block: four exchanges in a row of $p_x$ blocks, two in a column of $p_y$.
The first and the last exist only because the vectors of the conjugate gradients live on blocks. Keep these vectors on the $x$ lines, and they go away. In exchange, $f$ and the two face
coefficients move to $x$ lines once per solve, and the solution moves back.

Per rank, for $p = p_x p_y$ ranks, $N = n_x n_y$ cells and $k$ iterations per solve:

| | blocks, rows and columns (O-033) | x lines |
|---|---|---|
| all-to-all messages per iteration | $4(p_x-1) + 2(p_y-1)$ | $2(p_x-1) + 2(p_y-1)$ |
| numbers per iteration, at most | $6N/p$ | $4N/p$ |
| once per solve | nothing | $2(p_x-1)$ messages (three fields packed together), $4N/p$ numbers |
| halo per iteration | up to 4 messages, $2(n_x/p_x + n_y/p_y)$ numbers | 2 messages, $2 n_x$ numbers |

In numbers sent in the row it breaks even at $k = 2$.

## When it applies (preconditions)
- Several iterations per solve. It is 7.9 per step now; the absolute stop of [fewer-pressure-iterations](fewer-pressure-iterations.md) saves more than half of them, and with them more than half of this gain.
- At least one row per rank, $p \le n_y$. Beyond that, ranks without a row also have no share of the vector operations and the stencil. Today only the transform has this limit.

## Expected gain and why
All-to-alls and halos of the pressure solve per step, from the model's link costs with 7.9 iterations and the default process grid (PROJECTED, not measured):

| mesh | ranks | messages per iteration, blocks | x lines | blocks [µs] | x lines [µs] | share of the step saved |
|---|---|---|---|---|---|---|
| 200x80 | 16 (8 x 2) | 30 | 16 | 192 | 128 | 2 % |
| 200x80 | 48 (12 x 4) | 50 | 28 | 276 | 187 | 4 % |
| 200x80 | 64 (16 x 4) | 66 | 36 | 542 | 375 | 6 % |
| 400x160 | 48 (12 x 4) | 50 | 28 | 461 | 336 | 2 % |
| 400x160 | 128 (16 x 8) | 74 | 44 | 837 | 660 | 3 % |

The messages leave out the 2 to 4 halo messages; the times include them, and the exchanges once per solve. The work lost to an uneven number of rows per rank is **not** in the table. On 200x80 with 64 ranks some ranks have two rows and others one,
so the vector operations there take up to 1.6 times the mean.

## Costs and risks
- A second layout with its own halo exchange, stencil and coefficients, all in `flow/pressure.cpp`.
- Results change in the last digits, since the sums run in another order. O-033 did not have this problem.
- A process grid with $p_x \le p_y$ gets part of the same gain for free: 8 x 8 instead of 16 x 4 takes 42 instead of 66 messages, and only needs `px` and `py`. Try that first.

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| none | | no code was surveyed for this |

## How to measure it in our code
Count the all-to-all messages below the collectives, as in the record `2026-12-30-apratim-o033-pressure-messages`, then time the pressure solve on the target machine with both layouts. Worth building only if the pressure all-to-alls are still above about a tenth of the step there, after
the absolute stop and a better process grid.

## References
None. The counts follow from the layouts; the link costs are those of `bench/model/counterflow2d.py`.
