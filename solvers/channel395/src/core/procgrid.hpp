#pragma once
// Process-grid chooser for the 1 x py x pz x-pencil decomposition (A-003; card kb/techniques/process-grid-autotune.md).
//
// MPI_Dims_create picks the most square grid for the rank count and ignores the mesh. At scale that can be invalid: with
// N_y = 50..76 cells across the channel, 10^4 ranks give a 100 x 100 grid, and py > N_y leaves ranks without cells (T-019).
// chooseGrid() instead tries every factorisation np = py * pz that the solver can run, and returns the one with the lowest
// modelled communication time per step, the same per-rank model as bench/model/geometry.py (docs/reports/scaling-model.md):
//
//   T(py, pz) = alpha * (halo messages + sum over all-to-alls of (P - 1))
//             + beta  * (halo bytes    + sum over all-to-alls of 8 n (P - 1) / P)
//
// with n = Nx Ny Nz / np cells per rank, P the size of the all-to-all's sub-communicator (pz for X<->Z, py for Z<->Y), and
// halo bytes and messages from the exchange plan (planes with edges, face-only planes, exchange calls per step) over the
// faces that cross ranks: y faces between py blocks (walls at both ends), z faces between pz blocks (periodic; a rank that is
// its own z neighbour, pz = 1, sends nothing over the network). x is never split.
//
// Valid grids (the Poisson solver's three layouts, poisson_fft.hpp): py <= min(Ny, Nz) and pz <= min(Nx, Nz).
// alpha and beta are runtime config (CLAUDE.md rule 10): run.grid_alpha_s and run.grid_beta_s_per_byte, defaults = the
// ASSUMED InfiniBand-class network of bench/eval/spec.json (2 us; 48 ranks sharing 12.5 GB/s per node).
#include <string>
#include <vector>

namespace core {

// The defaults must equal the solver's measured traffic and bench/eval/spec.json (codes.ours.geometry, network):
// tests/comm_plan_test.py (ctest solver_comm_plan) checks all three. The latency term charges an all-to-all P - 1 messages
// (pairwise exchange); MPI libraries switch to Bruck-type algorithms (about log2 P rounds) for small messages, so at large P
// the latency term is pessimistic, and more so for the larger sub-communicator.
struct GridModel {
    double alpha = 2e-6;               // s per message (and per all-to-all partner)
    double beta = 48.0 / 12.5e9;       // s per byte per rank (ranks per node / node bandwidth)
    double edgePlanes = 10, facePlanes = 12, exchanges = 10;   // halo plan per step (src/case/channel.cpp)
    double alltoallsPerStep = 12;      // 4 transposes per Poisson solve x 3 RK stages, half on each sub-communicator
};

struct GridCost {
    int px = 1;                         // ranks across x (multigrid grids only; the FFT path keeps x whole)
    int py = 0, pz = 0;
    double latency = 0, bandwidth = 0;  // the two terms of T, seconds per step
    double total() const { return latency + bandwidth; }
};

// Modelled communication time per step of the grid 1 x py x pz for an Nx x Ny x Nz mesh (no validity check).
GridCost gridCost(int Nx, int Ny, int Nz, int py, int pz, const GridModel& m = {});

// True if the solver can run 1 x py x pz on this mesh.
bool gridValid(int Nx, int Ny, int Nz, int py, int pz);

// Every valid factorisation of np, cheapest first (ties: smaller py first). Empty if none is valid.
std::vector<GridCost> rankGrids(int np, int Nx, int Ny, int Nz, const GridModel& m = {});

// A-015 (ADR-0009): the multigrid's px x 1 x pz grid on the same model. The explicit terms' halo is gridCost's plan with x faces in
// place of y faces (x and z periodic: a split direction has 2 neighbours; the x exchange comes first, then z planes with the x
// ghosts). The multigrid adds its own one-plane exchanges: `exchanges` per step on the finest level, the bytes x 4/3 over the
// coarser levels, the messages on each of the `levels` levels. Valid: Nx % px == 0 and Nz % pz == 0.
struct MgHaloPlan {
    double exchanges = 3 * 2 * 8;   // finest level, per step: solves (3) x V-cycles (2) x (2 (pre + post) sweeps + residual + prolongation)
    int levels = 5;                 // levels of the hierarchy (PoissonMG::levelCount; 5 on 60x76x90)
};
GridCost mgGridCost(int Nx, int Ny, int Nz, int px, int pz, const MgHaloPlan& h = {}, const GridModel& m = {});

// Every valid px x 1 x pz factorisation of np, cheapest first (ties: smaller px first). Empty if none is valid.
std::vector<GridCost> rankMgGrids(int np, int Nx, int Ny, int Nz, const MgHaloPlan& h = {}, const GridModel& m = {});

// A-028: which multigrid grid `run.dims auto` runs. The halo time above is not enough: the compute per rank depends on the grid too.
// - span: agglomeration puts coarse levels on fewer ranks, and the critical-path work over the hierarchy (PoissonMG::spanRatio)
//   grows (a019: 1 x 1 x 2 on 60x76x90 runs every level below the finest on one rank). It stretches the multigrid's share of the
//   step only, not the explicit terms;
// - row length: the x-row kernels (A-005's per-row SIMD, the smoother's sweeps, the transfers) and the strided x-face packs pay a
//   per-row cost, so short x rows cost more per cell.
// Modelled compute per step = cellSeconds * n * ((1 - mgFraction) + mgFraction * span) * (1 + rowCells / nx), with
// n = Nx Ny Nz / np cells per rank and nx = Nx / px.
// Fit on 7 same-mesh grid pairs on lab-4 (mixed, 2 fixed V(2,1); a027-blockshape-lab-12900k-4: 4x1x1 vs 2x1x2 at stock and x4;
// a028-gridpairs-lab-12900k-4: 2x1x1 vs 1x1x2 at stock, x4, x16 and 2x1x2 vs 1x1x4 at x4, x16): mgFraction 0.49, rowCells 8 give the
// step ratios within 2.6 % rms and 6 of 7 winners (x4 np 2 is missed by 1.7 %). mgFraction is above the measured poisson_solve share
// (0.35-0.43) because the solve responds more than linearly to a large span (1x1x4 at x4: span x 1.44, solve x 1.42).
// The constants depend on the hardware and on the kernels (on A-019's older kernels 4x1x1 was the faster stock grid), so they are
// config (rule 10): run.grid_mg_cell_s, run.grid_mg_fraction, run.grid_mg_row_cells; refit them with an A-027-style A/B when the
// kernels change. The halo term uses the target network (GridModel): on one node, where the halo is shared memory, set
// run.grid_beta_s_per_byte (and alpha) to that machine's values, or the chooser trades compute for halo bytes the node never pays.
struct MgComputeModel {
    double cellSeconds = 2.5e-7;   // s per cell per step (a027: 211-295 ns on hierarchy-sized blocks, np 4, mixed, lab-4)
    double mgFraction = 0.49;      // share of the step the span stretches (the multigrid solve; fitted, see above)
    double rowCells = 8;           // per-row cost, in cells of an x row
};
double mgComputeSeconds(int Nx, int Ny, int Nz, int px, int pz, double span, const MgComputeModel& c = {});

// Index into `ranked` (rankMgGrids' order) of the grid with the least modelled compute (spans[q]) + halo time; ties keep
// rankMgGrids' order. Grids with span <= 0 (invalid) are skipped. Returns ranked.size() if none is valid.
size_t pickMgGrid(const std::vector<GridCost>& ranked, const std::vector<double>& spans, int Nx, int Ny, int Nz,
                  const MgComputeModel& c = {});

}  // namespace core
