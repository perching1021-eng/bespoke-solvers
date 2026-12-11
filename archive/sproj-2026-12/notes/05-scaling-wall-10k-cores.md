---
tags: [scaling, model, notes, plan]
---
# 05 · The 10k-core wall, and how to study it from a laptop

**The prof's statement:** the generally used channelFoam is bloated, uses bad data structures, and stops scaling at roughly 10,000 cores. The goal is to improve that.

**The obstacle:** a laptop has a handful of cores (yours: 8, of which 4 are fast P-cores). You cannot *observe* 10k-core behaviour directly.
**The way around it** (my assumption, see [[00-assumptions-and-open-questions]]): measure the pieces that set the wall, build a model, predict, then validate on the cluster once access is granted.

## Model
Time per step on $P$ ranks for a mesh of $n$ cells:
$$T(P)\approx\underbrace{\frac{n\,t_c}{P}}_{\text{compute}}+\underbrace{n_h\,(\alpha_p+\beta\,m(P))}_{\text{halo}}+\underbrace{n_r\,\alpha_r\lceil\log_2P\rceil}_{\text{reductions}}+T_{\text{wait}}(P)$$

| symbol | meaning | measured how (laptop) |
|---|---|---|
| $t_c$ | compute time per cell per step | single-core `run_strong.sh` |
| $n_h$, $m$ | halo messages per step, bytes each | `mpicount` (Isend/Irecv) |
| $n_r$ | global reductions per step | `mpicount` (Allreduce, ...) |
| $\alpha,\beta$ | network latency, inverse bandwidth | literature or OSU microbenchmarks on the cluster later (≈1–2 µs latency on InfiniBand-class networks) |
| $T_{\text{wait}}$ | imbalance and noise | `mpicount` blocked-seconds; grows with $P$ |

The wall sits where compute $\approx$ communication. Compute per rank shrinks like $1/P$ while the reduction term **grows** like $\log P$. Because $n_r$ is multiplied by the iteration count, cutting reductions per iteration, or iterations per step, moves the wall directly.

## Reproducing the per-rank regime on a laptop
At 10k cores, a 100M-cell run has about **10k cells per rank**. The 60k-cell `channel395` mesh on 6 ranks has the same per-rank load, but on your laptop 6 ranks would mix P- and E-cores. On the 4 P-cores use a ~40k-cell mesh instead: `bash bench/setup_case.sh 0.87 60` gives $2\cdot35\cdot22\cdot26=40{,}040$ cells, i.e. 10k cells per rank. Its compute/communication ratio and surface-to-volume ratio per subdomain are therefore representative, even though shared-memory MPI latency (~0.3–1 µs) is lower than a network's.

## A "worthwhile" first deliverable (proposal, to confirm)
1. A roofline point plus a single-node scaling curve with the bandwidth explanation ([[03-roofline]]).
2. Counts per step: reductions, halo messages, iterations ($n_r, n_h$), by solver section.
3. The model above, calibrated, predicting the wall for a given cluster latency.
4. One prototype that **reduces $n_r$ or its cost** (e.g. pipelined CG with `MPI_Iallreduce`, fusing reductions, or dropping per-step Courant/residual reductions), with laptop evidence (counts go down; time is no worse) and the model's prediction of the gain at 10k cores.

Related: the 2014 paper's core message, that every synchronisation point is a scaling wall, see [[papers/README|papers]].
