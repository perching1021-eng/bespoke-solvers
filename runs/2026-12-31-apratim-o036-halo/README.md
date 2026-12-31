# Cheaper halo exchanges (O-036)

**Result: built what is bit for bit the same, branch `apratim/O-036-halo` (996a7fbe) on top of #267.** All sides at once, and four exchanges per step fewer. PROJECTED: 1 to 8 % of a step from 256 ranks on, or 1 to 5 % if
messages sent together do not overlap at all. 
**Also built, same bits, on a branch of its own (`apratim/O-036-overlap`, 2f412ca4): computing the inside of a block while the scalars' ghosts travel** (section 7). Not worth it: ghost layers two cells deep.

All times are PROJECTED (network of `bench/model`, GRI, rows and columns, absolute stop, 3.4 iterations). Counts are measured. Nothing was timed.

## 1. A correction first
The halos are smaller than the task says: 1.1 of 5.0 ms per step on 800x320 with 1024 ranks, not 1.7 of 5.6. `bench/model` charges 64 bits per value, but since A-077 the transport stages send 32. A-078's byte count was made before that.
The new count confirms it: the bytes of the present code agree with 32-bit stages to 2 bytes per step (section 4).

## 2. The ways, time in halos per step [us], PROJECTED
| | 200x80: 64 | 256 ranks | 800x320: 256 | 1024 | 2048 ranks | 1600x640: 2048 ranks |
|---|---|---|---|---|---|---|
| cells per rank | 250 | 62 | 1000 | 250 | 125 | 500 |
| as in #267 | 334 | 333 | 1352 | 1093 | 1029 | 2226 |
| A. both directions of a pair at once | 298 | 285 | 1270 | 991 | 926 | 2088 |
| B. all four sides at once, where no corners are read | 263 | 237 | 1185 | 883 | 819 | 1941 |
| C. without the four exchanges a rank does not need | 288 | 288 | 1247 | 1009 | 950 | 2100 |
| **B and C, built** | **226** | **205** | **1093** | **815** | **756** | **1831** |
| and the inside computed meanwhile (upper bound) | 79 | 175 | 109 | 501 | 616 | 885 |
| and two cells deep for the scalars instead | 247 | 210 | 1178 | 842 | 768 | 1898 |
| rest of the step | 1693 | 1279 | 9029 | 3892 | 3101 | 6817 |

ASSUMED: of messages sent together, each after the first costs a quarter of a latency. With a full latency each, B and C still save 0.7 to 4.7 % of a step from 256 ranks on.
- **Corners** are read only from velocity, viscosity and density (shear stress, mass fluxes). Scalars, pressure and the divergence need none.
- **The inside meanwhile** is worth most at 250 to 2000 cells per rank: up to about a further 13 % of a step (1600x640, 1024 ranks). Below about 125 cells little inside is left. Upper bound: it takes for granted that messages travel without the
  processor's help, and that the split loops run as fast.
- **Two deep** is worse than B and C at every point but one (400x160 on 2048 ranks, 0.2 % better): the bytes stay the same, the rim is computed twice, and corners are needed again.

## 3. The four exchanges that were not needed
| exchange | why the rank has the values already |
|---|---|
| scalars at the start of a step | `expansion_rate` filled them at the end of the step before; nothing changes them in between |
| velocity in the first momentum stage | `project` filled them |
| pressure correction after the solve | it is a sum over search directions whose ghosts were exchanged in every iteration |
| extrapolated pressure | the pressure's halo is valid, so the extrapolation gives the neighbour's value |

At the outlets the ghosts depend on the new mass fluxes and are set again, without messages. The price: `q`, `w` and `p` must have valid halos between steps (in the README and the header). No code outside the solver changes them.

## 4. Counted against the model
GRI, 100x40, chemistry not shared, per step, busiest rank, 9.4 stages and 7.8 iterations (`bench/mpicount` linked in):
| grid | messages before | after | waits before | after | bytes before | after |
|---|---|---|---|---|---|---|
| 4 x 1 | 65.2 | 57.2 | 65.2 | 28.6 | 250570 | 197654 |
| 2 x 2 | 65.2 | 57.2 | 65.2 | 39.0 | 218520 | 172904 |
| 4 x 2 | 97.8 | 85.8 | 97.8 | 39.0 | 212693 | 161139 |
| 2 x 4 | 97.8 | 85.8 | 97.8 | 39.0 | 340893 | 271557 |

The model gives the same numbers in every cell but one (340891). On 800x320 with 1024 ranks: 216 to 200 messages, 216 to 73 waits, 443 to 359 kB.

## 5. The same bits
#267 (98d87707) against the branch, both with 17 digits in the output, every file and every step line (`raw/cmp.txt`): **39 of 39 runs the same.**
- One reaction, all 14 grids of 1, 2, 4, 6 and 8 ranks, 100x40 to 20 ms and 37x26 to 0.1 s.
- GRI, 100x40 to 5 ms on 7 grids, to 0.1 s (through ignition) on 4 x 2 and 2 x 2, and on 4 x 2 with several groups of scalars and with the element balance.

That such a comparison can see a last digit was shown in record `2026-12-30-apratim-o033-pressure-messages`, point 7. The solver's three tests pass.

## 6. Something for the first day on a cluster, no code
Ranks are numbered along the rows of blocks, so nearly all north-south neighbours sit on another node. A node's ranks as a tile of blocks (6 x 8, say) cut the halo time by about half from 1024 ranks on finer meshes, but make the row
exchanges of the pressure solve dearer. Together, PROJECTED: 1 to 11 % of a step from 256 ranks on (`raw/tiles.txt`), with a best tile that depends on the network. The launcher can place ranks this way; worth trying there.

## 7. The inside of a block meanwhile: built for the scalars
The ghosts at the domain's boundaries are set first, from the block's own cells. Then the messages start, the cells that touch no other rank's cells are advanced, and the rest follows. After each scalar the messages are tested once,
because many MPI libraries move them only inside a call.

| further saving, PROJECTED, upper bound [% of a step] | 64 ranks | 128 | 256 | 512 | 1024 | 2048 |
|---|---|---|---|---|---|---|
| 200x80 | 7.0 | 3.8 | 1.8 | 0.7 | | |
| 400x160 | 6.4 | 7.6 | 6.2 | 3.6 | 1.5 | 0.6 |
| 800x320 | 4.5 | 5.7 | 8.5 | 9.6 | 6.1 | 3.3 |
| 1600x640 | 2.9 | 3.9 | 6.1 | 9.6 | 12.2 | 9.9 |

- **It is an upper bound:** it takes for granted that messages travel while the rank computes. Only a run on a real network can show how much of it is there.
- **Same bits:** 43 of 43 runs (those of section 5, and blocks of 2 cells, which have no inside; `raw/cmp-overlap.txt`).
- **One rank is not slower:** nothing is split there. A first version was about 10 % slower in the scalars on one rank, because the loop read its coefficients through references; with copies the difference is gone. Seen on a laptop, not a timing claim.
- The momentum stages could do the same. That is worth at most about 2 % more and needs corners, so it is not built.

## Files
`raw/`: `halo.txt`, `tiles.txt` (all meshes and ranks), `count.txt`, `cmp.txt`; scripts `halo.py` and `tiles.py` (need `bench/model/counterflow2d.py` beside them as `cfmodel.py`), `check_count.py`, `count.sh`, `cmp.sh`. `cmp-overlap.txt`: the runs of section 7.
