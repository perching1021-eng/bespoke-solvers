// Geometric multigrid for the pressure equation  L phi = r : the same discrete operator as PoissonFFT
// (poisson_fft.hpp), solved iteratively with halo exchanges only (A-012 prototype; card halo-only-multigrid-pressure).
//
// L = periodic second differences in x and z (uniform dx, dz) + the y operator a, b, c (Neumann walls, graded y).
// The method is built for this anisotropy:
//   - smoother: y-line Gauss-Seidel, red-black in (i + k) (each line is one tridiagonal solve over the whole of y, so the
//     stiff, graded y direction is solved exactly and never coarsened);
//   - coarsening in x and z only, by 2 or 3 (MgOptions::maxFactor), coarsening a direction only while its spacing is within MgOptions::aniso
//     (2) times the smallest coarsenable spacing (dx = 3 dz on 60x76x90: z is coarsened alone first);
//   - transfers: cell averages down, bilinear (in x, z) interpolation up; the coarse operators are rediscretised;
//   - the coarsest grid (5x76x5 on 60x76x90) is gathered on every rank and solved directly (separable DFT in x, z + tridiagonal
//     in y).
// The constant in phi is fixed like PoissonFFT's: the mean over x and z of the last y row is 0.
//
// Decomposition: y whole on every rank, x and z split, i.e. a px x 1 x pz rank grid (A-013; px = 1 is the A-012 layout), with
// Nx % px == 0 and Nz % pz == 0. A level is coarsened in a direction only while the local count divides by the factor, so every
// level coarsens identically on every rank; coarsening stops when the local block cannot shrink further, and that level is the
// coarsest. Communication per V-cycle: one-cell halo exchanges in x (one face per side, strided, packed) and then in z (whole
// planes, x ghosts included, so corners are right) for each smoothing sweep (2), residual (1) and interpolation (1) on each
// level; one all-gather of the coarsest level over all ranks; plus one all-reduce per cycle when the tolerance is checked
// (none with a fixed cycle count, then one per solve). Coarse-level agglomeration (needed when px x pz is large) is not built:
// the gathered coarsest grid has px x pz blocks.
#pragma once
#include <complex>
#include <string>
#include <vector>
#include "decomp.hpp"
#include "field.hpp"

namespace core {

struct MgOptions {
    double tol = 1e-6;         // stop when ||r - L phi||_2 / ||r||_2 <= tol; 0: always run maxCycles cycles (fewer reductions)
    int maxCycles = 30;        // with tol > 0: the cap (exceeding it is counted, not fatal); with tol == 0: the cycle count
    int pre = 2, post = 1;     // smoothing sweeps before / after the coarse correction (a sweep = red lines then black)
    bool warm = false;         // start from the previous solve's phi times solve()'s guessScale (else from 0)
    double aniso = 2.0;        // coarsen a direction only while its spacing is < aniso x the smallest coarsenable spacing
    int gamma = 1;             // coarse-grid visits per level: 1 = V-cycle, 2 = W-cycle
    int maxFactor = 3;         // coarsen by 2 or 3 (big jumps leave modes neither grid handles); 5 or 7 only while the coarsest
                               // grid would otherwise keep more than 64 x-z cells
};

class PoissonMG {
public:
    // d: px x 1 x pz decomposition (Nx % px == 0, Nz % pz == 0); dx, dz, a, b, c as for PoissonFFT.
    PoissonMG(const Decomp& d, double dx, double dz, std::vector<double> a, std::vector<double> b, std::vector<double> c,
              const MgOptions& o = {});
    ~PoissonMG();
    PoissonMG(const PoissonMG&) = delete;
    PoissonMG& operator=(const PoissonMG&) = delete;

    // rhs: interior read (X layout). phi: interior set; ghosts untouched (exchange them after). guessScale: with warm, the first
    // iterate is guessScale x the previous solution (e.g. the ratio of RK stage lengths for a pressure increment).
    void solve(const Field& rhs, Field& phi, double guessScale = 1.0);

    // Counters over all solves so far (this rank).
    long solves() const { return solves_; }
    long cycles() const { return cycles_; }
    long capped() const { return capped_; }             // solves that stopped at maxCycles above tol
    double lastResidual() const { return lastRes_; }    // relative residual after the last solve (0 if not computed)
    double commSeconds() const { return commSeconds_; } // wall time in halo exchanges, the all-gather and reductions
    std::string describe() const;                       // the level hierarchy, for the log

private:
    struct Level {
        int nx = 0, nz = 0, NxG = 0, NzG = 0;    // local x, local z, global x, global z
        int ioff = 0, koff = 0;                  // first global x and z index of this rank's block
        int fx = 1, fz = 1;                      // coarsening factors to the next level
        double cx = 0, cz = 0;                   // 1/dx^2, 1/dz^2 (0 when that global count is 1)
        long sx = 0, sp = 0;                     // strides: row (nx + 2), plane (sx * Ny)
        std::vector<double> phi, rhs, res, inv, cp;   // fields with ghosts in x and z; Thomas factors of the line operator
        long at(int i, int j, int k) const { return (i + 1) + sx * j + sp * (k + 1); }
    };
    void ghosts(Level& L, std::vector<double>& f);
    void smooth(Level& L, int colour);
    void residual(Level& L);
    void restrictTo(int l);
    void prolongFrom(int l);
    void coarseSolve();
    void vcycle(int l);

    const Decomp& d_;
    int Ny_, px_, pz_;
    std::vector<double> xs_, xr_;   // packed x faces (send, receive), both sides
    std::vector<double> a_, b_, c_;
    MgOptions o_;
    std::vector<Level> lv_;
    // coarsest grid (global Nxc x Ny x Nzc, gathered on every rank): rhs, cos/sin tables, eigenvalues of the x-z part;
    // gathered blocks arrive in rank order, at global offsets (cio_, cko_) per rank
    int Nxc_ = 0, Nzc_ = 0;
    std::vector<int> cio_, cko_;
    std::vector<double> blocks_;
    std::vector<double> gath_, cosx_, sinx_, cosz_, sinz_, lam_, cpc_;
    std::vector<std::complex<double>> cA_, cB_;
    long solves_ = 0, cycles_ = 0, capped_ = 0;
    double lastRes_ = 0, commSeconds_ = 0;
};

}  // namespace core
