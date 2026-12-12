# Projecting all-to-alls against injection bandwidth only (full-bisection assumption)

- **Category:** 5
- **Kind:** anti-pattern (in projections)
- **Evidence level:** claimed (analytic models in the papers below; our network is ASSUMED, O-002)
- **Novelty:** established
- **Status:** idea: O-017 adds a bisection-limited scenario to `bench/model` (orch's requirement, 2026-12-12)
- **Predicted gain for channel395:** none directly. It keeps a layout from being chosen because of an optimistic network model. Under a
  3D-torus-like bisection, the per-rank time of a global all-to-all grows like $p^{1/3}$ at fixed bytes per rank. Every FFT-transpose
  layout then decays faster than our current model shows.

## Idea
`bench/model/geometry.py` charges every all-to-all byte at the per-node injection bandwidth ($\beta = R / B_\text{node}$), which is right
only for a full-bisection network.
- **Ibeid, Olson & Gropp (2020), eq. (11):** a pencil FFT costs $2(\sqrt P \alpha + \frac{N}{P}\beta)$ per rank.
- **Their eq. (12):** "on a 3-D torus network without task-aware process placement, the communication time is bounded by the bisection
  bandwidth $P^{2/3}\beta_\text{link}$", giving $2(\sqrt P \alpha + \frac{N}{P^{2/3}}\beta)$.
- **Gholami et al. (2016), §2.1:** distributed FFT communication $O(N/\sigma(p))$, with $\sigma(p)$ the bisection bandwidth.

Fat trees are often tapered and dragonflies have limited global links, so large all-to-alls see an effective per-node bandwidth that
falls with the number of nodes they span. Halo exchanges and reductions do not.

## When it applies (preconditions)
Any projection of an all-to-all whose communicator spans many nodes. It does not apply to communicators inside a node, nor to halo-only
methods.

## Expected gain and why
Scenario for O-017: the effective per-node all-to-all bandwidth is $B_\text{node} \min(1, (m/m_0)^{-1/3})$, where $m$ is the number of
nodes the communicator spans and $m_0$ the size of a full-bisection island (ASSUMED, e.g. 64–512 nodes; swept). With this scenario
the as-built 60x76x90 weak projection falls faster beyond $m_0$, and node-local communicators lose nothing.

## Costs and risks
None in the code. In the projection it adds one ASSUMED parameter ($m_0$) that the target cluster's topology would fix (O-002).

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| `bench/model/geometry.py` (as of #45) | `step()` | `beta = ranks_per_node / node_bandwidth_Bps` for halo and all-to-all bytes alike |

## How to measure it in our code
Not measurable on our machines (one node, or 1 GbE between lab desktops). Only on the target cluster: an all-to-all bandwidth sweep over
node counts (OSU `osu_alltoall`) would calibrate $m_0$ and the exponent.

## Used in our solvers
`bench/model` (O-017 PR, pending).

## References
- H. Ibeid, L. Olson, W. Gropp, arXiv:1810.11883 (2020), §4.1.3, eqs. (11)–(12).
- A. Gholami et al., SISC 38 (2016), arXiv:1408.6497, §2.1.
- A. Czechowski et al., "On the communication complexity of 3D FFTs and its implications for exascale", ICS'12, doi:10.1145/2304576.2304604 (not read; cited by both).
- D. De Sensi et al. (cited in Diez Sanhueza et al. 2025): Leonardo outperformed LUMI by almost 50 % in all-to-all goodput at scale (not read).
