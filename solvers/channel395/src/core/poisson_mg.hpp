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
//   - the coarsest grid (5x76x5 on 60x76x90) is gathered on every rank holding it and solved directly (separable DFT in x,
//     z + tridiagonal in y).
// The constant in phi is fixed like PoissonFFT's: the mean over x and z of the last y row is 0.
//
// Decomposition: y whole on every rank, x and z split, i.e. a px x 1 x pz rank grid (A-013; px = 1 is the A-012 layout), with
// Nx % px == 0 and Nz % pz == 0. The hierarchy is decided from the GLOBAL counts by the 1-rank rule (A-015), so it is the same on
// every layout. When a rank's block is not divisible by a level's factor, that level is first agglomerated: the blocks of a
// group of gx x gz neighbouring ranks are gathered on the group's leader (the smallest group that makes the merged block
// divisible), and the coarser levels run on the leaders only, with their own Cartesian communicator; the other ranks wait for
// the correction. With global red-black parity the multigrid result is then the same on every layout up to the order of the
// norm sums. Communication per V-cycle: one-cell halo exchanges in x (one face per side, strided, packed) and then in z (whole
// planes, x ghosts included, so corners are right) for each smoothing sweep (2), residual (1) and interpolation (1) on each
// level, among the ranks holding it, minus the first post-smoothing sweep's (A-039: the interpolation also corrects the fine
// ghosts, which then hold the neighbour's new values); a gather (down) and a scatter (up) in each merge group at each agglomeration; one
// all-gather of the coarsest level over the ranks holding it; plus one all-reduce per cycle when the tolerance is checked (none
// with a fixed cycle count, then one per solve).
//
// Mixed precision (MgOptions::mixed, A-016): each cycle solves for a correction in FP32 on every level (half the bytes of the
// smoother and of every halo message), from the FP64 residual of the FP64 solution on the finest level; the correction is added in
// FP64. The first cycle from a zero guess takes the rhs itself. The coarsest solve stays in FP64 (it is tiny).
#pragma once
#include <mpi.h>
#include <array>
#include <complex>
#include <functional>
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
    bool mixed = false;        // FP32 cycles on the correction, FP64 residual and update on the finest level (A-016)
    bool timers = false;       // per-kernel wall-time split, kernelSeconds() (A-020); off: no clock reads beyond commSeconds()
    bool fusedSmooth = true;   // A-030: each sweep's two colours in one pass over the level (bitwise identical; false: two passes)
    double fuseMinBytes = 4194304;   // A-030: fuse only levels with phi + rhs >= this on a rank (hardware-dependent, about the
                                     // last-level cache per rank; rule 10: runtime config, poisson.mg_fuse_min_bytes)
    bool fusedRestrict = true; // A-031: residual restricted row by row, no fine residual array (bitwise identical; false: two passes)
    bool ghostInterp = true;   // A-039: the coarse correction is interpolated into the fine ghosts too, so the first post-smoothing
                               // sweep needs no exchange (one fewer per level visit; bitwise identical; false: exchange as before)
    bool caSmooth = false;     // A-041: 2-deep x-z ghosts; a sweep (colour c, then 1 - c) takes one exchange: colour c is smoothed in the
                               // first ghost ring too (the neighbour's lines, same operands and arithmetic), so colour 1 - c needs none.
                               // The rhs ring goes in the first sweep's slot (phi zero there), the residual's exchange is 2 deep and,
                               // with ghostInterp, the interpolation fills both rings, so the first post sweep needs none. 4 exchanges per
                               // level visit instead of 6 (V(2,1)); bitwise identical. Levels with fewer than 2 cells across x or z on a
                               // rank, or an odd global count in x or z, sweep as before (caLevel)
    bool e1Fp32 = true;        // A-053: mixed, zero guess, tol 0 and exactly 2 fixed cycles (the channel's operating point): the first
                               // cycle's correction e1 stays in FP32 (a second FP32 finest-level array, swapped in) and is read as
                               // 0 + double(e1) by the second cycle's residual and the final pass, instead of forming the FP64
                               // phi = 0 + e1 (a full-array pass). Bitwise identical; false: as before. Other settings never take it
    int aggGroup = 2;          // A-043: the smallest merge group per direction when a level is agglomerated (A-015): the smallest
                               // g >= aggGroup dividing the ranks across that direction that makes the merged block divisible (else
                               // all of them). 2: the smallest divisible group (default, as before); 4: 4 x 4 groups, half the
                               // agglomeration steps (gathers and scatters per cycle), each gathering 16 blocks. Same hierarchy and
                               // arithmetic; only which rank holds a coarse block changes (poisson.mg_agg_group)
    double fp64Shift = 0x1p-16;   // A-054 (external review ITEM 3): mixed only. The first level whose x-z shift is below this
                                  // fraction of the largest y diagonal, 2 (cx + cz) / max_j |b_j|, and every coarser level run in FP64:
                                  // FP32 keeps 24 bits, so below 2^-24 the shift is lost from the operator and the line factors, and
                                  // coarse levels of a large weak problem then stall or diverge (record item3-fp32-coarse-shift-probe).
                                  // 2^-16 keeps at least 8 bits of the shift; 2^-20 (4 bits) left a level-0-only FP32 solve 2x FP64's
                                  // 2-cycle residual at p = 1e6 (record a054-check-d1).
                                  // The FP32 cycle hands that level's rhs and phi to the FP64 hierarchy and takes phi back (copies on
                                  // the rank, no messages). Level 0 below it: the whole solve in FP64 (mixed off). The coarsest level
                                  // is not tested (coarseSolve is FP64 anyway). The scorecard meshes have no such level, so their
                                  // solves are unchanged. 0: off (poisson.mg_fp64_shift)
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
    void solve(const Field& rhs, Field& phi, double guessScale = 1.0, double* sumAlso = nullptr, int nAlso = 0);   // sumAlso: below
    // A-032: the same solve with the rhs produced one x row at a time: rhsRow(j, k, row) writes the n[0] interior values of row
    // (j, k) into row, in place of rhs(0..n[0]-1, j, k). Lets the caller compute the rhs straight into the solver's own array (no
    // rhs Field written and read back). Results are bitwise those of solve(Field) on a Field holding the same values.
    using RowFn = std::function<void(int j, int k, double* row)>;
    // A-042: sumAlso[0..nAlso) (nAlso <= kMaxAlso) are summed over all ranks in the solve's last reduction instead of one of their own,
    // and replaced by the global sums. They are read after the rhs rows are written (rhsRow may accumulate into them) and before the
    // last reduction; phi is bitwise the same as without them.
    static constexpr int kMaxAlso = 4;
    void solve(const RowFn& rhsRow, Field& phi, double guessScale = 1.0, double* sumAlso = nullptr, int nAlso = 0);

    // Counters over all solves since construction or the last resetCounters() (this rank).
    // A-061 (A5): resetCounters() zeroes them (solves, cycles, capped, ghost skips, comm and kernel seconds, the per-level ghost
    // counts and times) for a measured window that starts after warm-up steps; the arithmetic does not depend on them (the
    // cold first solve of a warm-started solver is tracked separately).
    void resetCounters();
    long solves() const { return solves_; }
    long cycles() const { return cycles_; }
    long capped() const { return capped_; }             // solves that stopped at maxCycles above tol
    long ghostSkips() const { return ghostSkips_; }     // A-039: exchanges with MPI neighbours that ghostInterp saved (this rank)
    double lastResidual() const { return lastRes_; }    // relative residual after the last solve (0 if not computed)
    double commSeconds() const { return commSeconds_; } // wall time in halo exchanges, the all-gather and reductions
    // With MgOptions::timers (A-020), exclusive wall time per kernel over all solves (this rank): ghost exchange (pack, MPI,
    // unpack), smoothing and residual arithmetic, restriction and prolongation (with the agglomeration gather/scatter), the
    // coarsest-grid solve, and the rest of solve() (copies in and out, FP32 conversion, norms, the constant). The kernels
    // sum to solveSeconds(). All zero without timers.
    enum Kernel { kGhosts, kSmooth, kResidual, kRestrict, kProlong, kCoarse, kOther, kNumKernels };
    static const char* kernelName(int k);
    double kernelSeconds(int k) const { return kt_[size_t(k)]; }
    double solveSeconds() const { return solveSeconds_; }
    std::string describe() const;                       // the level hierarchy, for the log
    // Levels of the hierarchy for an Nx x Nz (x-z) mesh with spacings dx, dz, on any layout (agglomerations not counted); for
    // the process-grid model (core::rankMgGrids) before a decomposition exists.
    static int levelCount(int Nx, int Nz, double dx, double dz, const MgOptions& o);
    // Critical-path work of the hierarchy on a px x 1 x pz grid relative to perfect scaling: sum over levels of (x-z cells / ranks
    // holding the level) / sum of (cells / px pz). 1: no level is agglomerated; above 1: levels run on fewer ranks (A-015), e.g.
    // 1.38 for 60x76x90 on 1 x 1 x 2, where the first coarsening (z by 2) does not divide 45. 0: Nx % px or Nz % pz != 0.
    static double spanRatio(int Nx, int Nz, double dx, double dz, int px, int pz, const MgOptions& o);
    // A-023: the ghost exchange per level on this rank (index 0 = finest; FP64 and FP32 hierarchies summed). Needs timers for
    // the seconds; calls count every ghosts() call, including the local periodic copies of a level with one rank across x and z.
    struct LevelGhosts {
        int nxG = 0, nzG = 0, px = 1, pz = 1;   // the level's global x-z size and the ranks holding it
        bool active = false;                    // this rank holds a block of it
        long calls = 0;
        double seconds = 0, mpiSeconds = 0;     // the whole exchange (pack, MPI, unpack) and the MPI calls in it
    };
    std::vector<LevelGhosts> ghostSplit() const;
    int aggSteps() const {                              // A-043: agglomeration steps on this rank's chain of levels (rank 0: all)
        int n = 0;
        for (const auto& L : lv_) n += L.agg ? 1 : 0;
        return n;
    }
    int fp64From() const { return fp64From_; }          // A-054: the first level run in FP64 in a mixed solve (-1: none)
    bool mixed() const { return o_.mixed; }             // FP32 cycles (false also when A-054 put level 0 in FP64)
    int coarsestRanks() const {                         // ranks the coarsest level is gathered over (0: not on this rank)
        return lv_.back().active ? lv_.back().px * lv_.back().pz : 0;
    }

private:
    struct Geom {
        int nx = 0, nz = 0, NxG = 0, NzG = 0;    // local x, local z, global x, global z
        int ioff = 0, koff = 0;                  // first global x and z index of this rank's block
        int fx = 1, fz = 1;                      // coarsening factors to the next level
        double cx = 0, cz = 0;                   // 1/dx^2, 1/dz^2 (0 when that global count is 1)
        int G = 1;                               // ghost depth in x and z (A-041: 2 with MgOptions::caSmooth)
        long sx = 0, sp = 0;                     // strides: row (nx + 2 G), plane (sx * Ny)
        long at(int i, int j, int k) const { return (i + G) + sx * j + sp * (k + G); }
        // where the level lives (A-015)
        bool active = true;                      // this rank holds a block of it (false: agglomerated onto another rank)
        bool agg = false;                        // made by agglomerating the level above: the same grid on fewer ranks
        int px = 1, pz = 1;                      // ranks holding it, across x and z
        MPI_Comm comm = MPI_COMM_NULL;           // those ranks, Cartesian px x 1 x pz (above any agglomeration: d's)
        int nbr[2][2] = {{MPI_PROC_NULL, MPI_PROC_NULL}, {MPI_PROC_NULL, MPI_PROC_NULL}};   // x low/high, z low/high, in comm
        int gx = 1, gz = 1;                      // agg: ranks merged per block, across x and z
        MPI_Comm group = MPI_COMM_NULL;          // agg: the merge group of this rank (leader: rank 0)
        int mnx = 0, mnz = 0;                    // agg: one member's block (the level above's local size)
        long ghostCalls = 0;                     // A-023: ghosts() calls on this level, and (timers) their time and MPI time
        double ghostS = 0, ghostMpiS = 0;
    };
    template <class T>
    struct Level : Geom {
        std::vector<T> phi, rhs, res, inv, cp;   // fields with ghosts in x and z; Thomas factors of the line operator
        std::vector<T> tbuf;                     // agg: gather / scatter buffer (leader: gx gz member blocks; member: its own)
        // A-023: phi, ghosts included, was zero-filled on every rank holding the level and is not smoothed yet, so the first
        // pre-smoothing pass needs no exchange (its ghosts are zeros already)
        bool phiZero = false;
        bool rhsRing = false;                    // A-041: the rhs's first ghost ring holds the neighbours' current rhs
    };
    Level<double> agglomerate(const Level<double>& L, int gx, int gz);
    template <class T> void ghosts(Level<T>& L, std::vector<T>& f, int depth = 1);   // depth <= L.G cells (A-041)
    template <class T> void smooth(Level<T>& L, int colour, bool ghostsKnown = false);
    template <class T> void smoothLines(Level<T>& L, int colour, int k, int ilo, int ihi);
    template <class T> void smoothPair(Level<T>& L, int c, bool ghostsKnown = false);   // A-030: smooth(c); smooth(1 - c) in one pass
    template <class T> void smoothPairCA(Level<T>& L, int c, bool exch);   // A-041: the same sweep with one 2-deep exchange
    // A-041: a level sweeps with one 2-deep exchange when its blocks are at least 2 wide and its global counts are even. With an odd
    // count, the lines on the two sides of the periodic wrap have the same colour and each must read the other's old value, which the
    // in-place ring sweep cannot give (and the ring's parity from the unwrapped index would be wrong there). Global, so the same on
    // every rank (matching message sizes).
    bool caLevel(const Geom& L) const {
        return o_.caSmooth && L.G >= 2 && L.nx >= 2 && L.nz >= 2 && L.NxG % 2 == 0 && L.NzG % 2 == 0;
    }
    // Fine ghost rings prolongFrom(F <- C) interpolates too: 0 without ghostInterp or from an agglomerated level; 2 when F sweeps with
    // caSmooth and C can send 2 rings; else 1
    int interpRings(const Geom& F, const Geom& C) const {
        if (!o_.ghostInterp || C.agg) return 0;
        return caLevel(F) && C.G >= 2 && C.nx >= 2 && C.nz >= 2 ? 2 : 1;
    }
    template <class T, class U> void residual(Level<T>& L, std::vector<U>& out, int depth = 1);
    // A-053: rhs - L phi on the finest level with phi = 0 + e1 held in FP32 (e1_), into the FP32 correction's rhs
    void residualE1(Level<double>& L, Level<float>& F);
    bool e1Path() const { return o_.e1Fp32 && o_.mixed && !o_.warm && o_.tol <= 0 && o_.maxCycles == 2; }
    template <class T> void restrictTo(std::vector<Level<T>>& lv, int l);
    template <class T> void residualRestrict(std::vector<Level<T>>& lv, int l, int depth = 1);   // A-031: residual + restrictTo
    template <class T> int prolongFrom(std::vector<Level<T>>& lv, int l);   // fine ghost rings updated too (A-039, A-041): 0, 1 or 2
    template <class T> void coarseSolve(Level<T>& C);
    template <class T> void vcycle(std::vector<Level<T>>& lv, int l);
    void fp64Cycle(int l);   // A-054: one visit of level l (and below) in the FP64 hierarchy, from and back to the FP32 level l
    template <class T> T* faceBuf(bool recv);   // packed x faces (send or receive), both sides

    const Decomp& d_;
    int Ny_, px_, pz_;
    std::vector<MPI_Comm> owned_;   // communicators made for agglomerated levels (freed by the destructor)
    std::vector<double> xs_, xr_;   // packed x faces (send, receive), both sides
    std::vector<float> xsf_, xrf_;  // the same for the FP32 levels (mixed)
    std::vector<double> a_, b_, c_;
    MgOptions o_;
    std::vector<Level<double>> lv_; // the hierarchy (mixed: only the finest level holds data: solution, rhs, residual in FP64)
    std::vector<Level<float>> lf_;  // mixed: the hierarchy in FP32, for the correction
    std::vector<float> e1_;         // A-053 (e1Path): the first cycle's correction, finest-level layout, ghosts included
    int fp64From_ = -1;             // A-054: see MgOptions::fp64Shift (-1: no level in FP64 beyond the coarsest solve)
    // coarsest grid (global Nxc x Ny x Nzc, gathered on every rank holding that level): rhs, cos/sin tables, eigenvalues of the
    // x-z part; gathered blocks arrive in the rank order of that level's communicator, at global offsets (cio_, cko_) per rank
    int Nxc_ = 0, Nzc_ = 0;
    std::vector<int> cio_, cko_;
    std::vector<double> blocks_;
    std::vector<double> gath_, cosx_, sinx_, cosz_, sinz_, lam_, cpc_;
    std::vector<std::complex<double>> cA_, cB_;
    long solves_ = 0, cycles_ = 0, capped_ = 0, ghostSkips_ = 0;
    bool solved_ = false;           // A-061 (A5): a solve has been done (the warm start's guess exists); not reset with the counters
    double lastRes_ = 0, commSeconds_ = 0;
    std::array<double, kNumKernels> kt_{};   // A-020: see kernelSeconds()
    double solveSeconds_ = 0;
    double tic() const { return o_.timers ? MPI_Wtime() : 0.0; }
    void toc(int k, double t0) {
        if (o_.timers) kt_[size_t(k)] += MPI_Wtime() - t0;
    }
    double innerSeconds() const;   // the kernels other than kOther, summed
};

}  // namespace core
