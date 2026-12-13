# Run: a003-procgrid-projection (A-003: run.dims=auto against MPI_Dims_create's grid, modelled communication; PROJECTED, network ASSUMED)

**Why:** ledger §2's A-003 row quoted "~3× less modelled comm time at $10^3$–4096" from PR #40's description, with no record (O-018
"register or drop").

**What:** `python3 solvers/channel395/tools/procgrid_projection.py --mesh 60x76x90` (`projection.txt`) and `--check` (`check.txt`,
rc 0), at main (`commit.txt`). The tool mirrors the solver's chooser (`src/core/procgrid.cpp`, the FFT layout's transposes of A-003),
with the network ASSUMED (α 2 µs, β = 48 ranks / 12.5 GB/s per node). The strong problem is $10^9$ pimpleFoam cells = 129×129 boxes,
6.83e9 of ours.

**Result** (identical to PR #40's table):

| ranks | MPI default ($p_y \times p_z$) | valid | auto | modelled comm, MPI / auto |
|---|---|---|---|---|
| 1000 | 40×25 | yes | 1×1000 | **3.47** |
| 4096 | 64×64 | yes | 4×1024 | **2.95** |
| 10 000 | 100×100 | no ($p_y > N_y = 76$) | 8×1250 | — |
| 32 768 | 256×128 | no | 16×2048 | — |
| 100 000 | 400×250 | no | 40×2500 | — |

- Where MPI's grid is valid, `auto` is 2.95–3.47× cheaper in modelled communication: with $p_y$ small, the Z↔Y transpose needs little
  or no communication.
- At $\ge 10^4$ ranks MPI's most-square grid is not valid for this mesh, and `auto` is.
- This is the FFT layout's model. The scorecards since v3 use the multigrid with its own chooser (A-028).
