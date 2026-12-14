# Multigrid coarse-level agglomeration schedule: fewer, larger (node-aligned) merge steps

- **Category:** 2 (linear solvers), 5 (communication)
- **Kind:** technique
- **Evidence level:** claimed (Reisner, Olson & Moulton, arXiv 1803.02481; PETSc at extreme scale, arXiv 1604.07163; HPGMG-FV tree agglomeration); counts derived (A-037)
- **Novelty:** established
- **Status:** measured, opt-in (A-043, `poisson.mg_agg_group`, default 2; `a043-agg-group-lab-12900k-2`)
- **Predicted gain for channel395:** merge $4\times4$ (16) rank groups per agglomeration step instead of $2\times2$. At $3\cdot10^5$–$10^6$
  ranks the steps drop from 7–8 to 4, so **group collective calls per step go 90–102 → 54 (−40 to −47 %)**. But the **critical-path
  rounds do not shrink**: a 16-rank gather is a 4-round tree, two 4-rank gathers are 2 + 2, so the path is 0 to +2 % at
  $3\cdot10^5$–$10^6$. Messages, halo rounds and bytes are unchanged (`a037-comm-counts-v9`). What it buys is fewer calls
  (per-call overhead) and, with node-aligned groups, gathers that stay inside a node. It ranks low on counts. Bitwise identical,
  except the coarsest solve's sum order.

## Idea
When a rank's block on a level cannot be coarsened further, ours gathers the blocks of the smallest neighbouring group that makes the
merged block divisible, typically $2\times2$, on the group's leader (`PoissonMG::agglomerate`). Coarser levels run on the leaders.
Each cycle then pays a gather (down) and a scatter (up) per agglomeration step, plus one all-gather of the coarsest level. At $10^6$
ranks v9's rule gives $\lceil\log_4(10^6/25)\rceil = 8$ steps, i.e. 17 collectives per cycle and 102 per step.

Larger groups (16, or a whole node's $6\times8$ block) reach the coarse rank count in fewer steps. Each step gathers more, but each
gathered block is tiny at that depth. Aligning the first groups with nodes makes those gathers intra-node (see
[node-aware-halo-placement](node-aware-halo-placement.md)).

## When it applies (preconditions)
- Recursive agglomeration down to few ranks: ours (A-015).
- A group size that keeps the merged block divisible by the next level's coarsening factor. A $4\times4$ group merges 4 blocks per direction, so the merged block is always divisible by the next factor 2. The constraint is on the rank grid instead: the ranks holding the level must be a multiple of 4 in x and in z down the chain, or the last group is ragged.

## Expected gain and why
- **Bound:** small-group collective calls, $2n_\text{agg}+1$ per cycle. Their tree depth, $2n_\text{agg}\log_2 g$ rounds, is fixed by the total reduction factor $g^{n_\text{agg}} \approx p/25$.
- **Before → after per step:** 90 → 54 ($3\cdot10^5$), 102 → 54 ($10^6$).
- **Data:** group 16 means each leader receives 15 blocks instead of 3. At the agglomerated depth a block is a few y-lines (×50 cells), well under 1 KB per rank.
- Small next to the halo rounds (1 076–1 364 per step). This matters once [communication-avoiding-mg-smoothing](communication-avoiding-mg-smoothing.md) has halved those.

## Costs and risks
- **Code:** the group choice in `PoissonMG` (today the smallest divisible group) becomes a runtime option with a minimum group size.
- **Load imbalance:** idle ranks wait longer on coarse levels. That is the same as now, in fewer, larger steps.
- **Accuracy:** none. The hierarchy and the smoothing are the same; only which rank holds a coarse block changes. Global red-black parity keeps the result layout-independent up to sum order.

## Where seen
| Code | Where | Notes |
|---|---|---|
| BoxMG (Reisner, Olson & Moulton 2018) | recursive coarse-grid redistribution guided by a performance model | to 500K+ cores |
| PETSc (arXiv 1604.07163) | agglomeration onto sub-communicators ("telescope") | coarse levels on fewer ranks |
| HPGMG-FV | tunable tree-like agglomeration | |

## How to measure it in our code
- `--mpicount` collectives per step at 16–64 ranks (with groups of 4 vs 16 only visible when there are enough ranks to agglomerate twice): on one desktop up to 16 ranks; mostly a model / cluster item.
- `mg_k_restrict_s` / `mg_k_prolong_s` timers per level.

## Measured (A-043, lab-2 jobs 389–390, `a043-agg-group-lab-12900k-2`)
- **Bitwise:** `restart.bin` identical with groups of 4 and of 2, and the default identical to main, on 4 layouts (x16 and stock, 4x1x2 and 4x1x4).
- **Calls** (mpicount, per rank per step, 4 vs 2): Gather and Scatter mean −17 % (np 8) to −20 % (np 16); on rank 0 at np 16, 6 against 12.
- **Not predicted above: fewer critical-path messages.** Rank 0's Isends fall −9 % (x16 np 8), −18 % (x16 np 16) and −26 % (stock np 16).
  - A level merged straight onto one rank ($4\times1\times4 \to 1\times1\times1$) copies its ghosts locally.
  - The $2\times2$ chain kept an intermediate $2\times1\times2$ level that exchanged over MPI on every visit.
  - So skipping intermediate steps also removes those levels' halo rounds, not only the collective calls.
- **Cost:** the multigrid span rises, because more coarse-level work sits on fewer ranks:
  - +0.2 % and +1.4 % on x16 (np 8, np 16);
  - +4 % and +20 % on stock (tiny blocks).
- **Not projected:** the model's multigrid term has no per-level rank count. The default stays 2 until a cluster evaluation (O-002).

## Used in our solvers
Agglomeration itself: A-015 (`core/poisson_mg`). Opt-in schedule: `MgOptions::aggGroup` / `poisson.mg_agg_group` (A-043).

## References
- A. Reisner, L. Olson, J. D. Moulton, "Scaling structured multigrid to 500K+ cores through coarse-grid redistribution", SIAM J. Sci. Comput. (2018). https://arxiv.org/pdf/1803.02481
- PETSc extreme-scale multigrid, arXiv 1604.07163. https://arxiv.org/pdf/1604.07163
- HPGMG-FV proxy app slides. https://CRD.lbl.gov/assets/pubs_presos/HPGMG-FV-FF2-Proxy-App.pdf
