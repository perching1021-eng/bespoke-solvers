# Balance chemistry separately from the flow domain

- **Category:** 5
- **Kind:** technique
- **Evidence level:** claimed (papers, OpenFOAM add-on)
- **Novelty:** recent
- **Status:** idea, for O-027
- **Predicted gain for counterflow2d:** recovers max/mean of the chemistry time per rank. Needs the measured cost per cell (O-024)

## Idea
Stiff cells sit in and near the flame, so an equal split of cells is an unequal split of work. Keep the flow decomposition for halos, and
ship chemistry problems (state in, state out) from busy ranks to idle ones. Each cell's cost is its last measured ODE step count.

## When it applies (preconditions)
Chemistry dominates the step, and shipping a cell is far cheaper than solving it. A GRI state is about 55 doubles (440 bytes) each way.

## Expected gain and why
Attacks load balance. Claimed for DLBFoam: 4.2–4.5× on 32 processes and 1.7–2.9× on 8–32 processes, both in 2D reacting shear layers. Our gain can be smaller,
because OpenFOAM's cold cells are integrated too (`Treact` defaults to 0).

## Costs and risks
A global gather of rank costs is a synchronisation per step. At $10^4$ ranks, balance within a node or a neighbourhood first. A faster kernel
lowers the gain, so measure the imbalance with our kernel and not with OpenFOAM's.

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| DLBFoam | arXiv 2011.07978, 2105.12070, 2112.05834; github.com/blttkgl/DLBFoam-1.0 | OpenFOAM add-on; also maps low-reactivity cells from a reference cell. **A fair tuned OpenFOAM baseline may have to include it** (O-023) |

## How to measure it in our code
Chemistry time per rank: max/mean with and without balancing, plus the time spent in the balancing messages.

## Used in our solvers
Not yet.

## References
- Tekgül et al., arXiv 2011.07978. Morev et al., arXiv 2105.12070 and 2112.05834.
