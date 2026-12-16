// The channel395 flow solver: staggered grid, RK3 + projection, direct
// pressure solve. Every formula is in notes/08-channel395-solver-design.md
// (section numbers below refer to it).
//
// Storage (x-pencil layout, local indices, one ghost layer):
//   U[0] = u(i,j,k) at the low-x face of cell (i,j,k)
//   U[1] = v(i,j,k) at the low-y face; v(i,0,k) on the bottom-wall rank and the
//          top ghost v(i,n1,k) on the top-wall rank are the walls: always 0
//   U[2] = w(i,j,k) at the low-z face
//   p, nu at cell centres (nu = nu_molecular + nu_t)
#pragma once
#include <memory>
#include <vector>
#include "../core/poisson_fft.hpp"
#include "../core/poisson_mg.hpp"
#include "grid.hpp"

namespace chan {

enum class Forcing { None, FlowRate, Gradient };
// O-016 (card pressure-once-per-rk-step, Le & Moin 1991): project after every RK3 stage (All), or only after the last (Last).
// With Last, stages 1-2 use the guess's pressure gradient explicitly and the one projection removes the whole step's divergence.
enum class PressureStages { All, Last };
enum class PressureGuess { Previous, Extrapolated, Zero };   // Last only: p^n (Le & Moin), linear extrapolation in time, or none
// A-012 (card halo-only-multigrid-pressure): the direct FFT solver, or multigrid on the same operator (1 x 1 x pz grids).
enum class PoissonSolver { Fft, Mg };

struct Params {
    double nu = 2e-5;                  // molecular viscosity
    double dt = 0.3;  // A-006: same accuracy as 0.2 on 40x50x30 (a006-dt0-3) and as 0.15 on 40x50x60
                      // (t017-z2-dt015); not on 80x50x60 (CFL ~2). Use time.cfl for other meshes (A-007)
    Forcing forcing = Forcing::FlowRate;
    double Ubar = 0.1335;              // FlowRate: bulk velocity to hold (§4 step 5)
    double G = 0.0;                    // Gradient: constant body force in x
    bool les = false;                  // WALE eddy viscosity (§7)
    double Ck = 0.094, Cw = 0.325;     // WALE coefficients (OpenFOAM defaults)
    core::FftOptions fft;              // FFTW plan flag + wisdom file (poisson.fftw_plan, poisson.fftw_wisdom; A-002)
    PressureStages pressureStages = PressureStages::All;   // time.pressure_stages (O-016)
    PressureGuess pressureGuess = PressureGuess::Previous; // time.pressure_guess (O-016; used with Last only)
    PoissonSolver poissonSolver = PoissonSolver::Fft;      // poisson.solver (A-012)
    core::MgOptions mg;                                    // poisson.mg_* (A-012; used with Mg only)
    bool mgGuessScaled = false;                            // poisson.mg_guess=scaled: previous phi x (this a dt / last a dt)
    bool projectionFused = true;                           // poisson.projection_fused (A-032): fewer passes, bitwise the same
    bool reductionsFused = false;                          // poisson.reductions_fused (A-042): the bulk sum rides on the MG solve's
                                                           // last reduction (mg + flow-rate forcing; rounding-level change)
    bool waleSimd = true;                                  // sgs.wale_simd (A-034): updateNut by rows under omp simd, rounding-level (A-035)
    bool momentumReciprocal = true;                        // momentum.reciprocal (A-049; default since 2026-12-14, the v8 headline's
                                                           // setting; false restores the divisions): rhs multiplies by reciprocals of
                                                           // the row-invariant lengths instead of dividing (rounding-level)
    // A-071: the next three are default since 2026-12-16 (Aniruddh's decision; the v9 headline's setting, validated by
    // scorecard-v9-d1-levers-ofhyg-a2 and a063-regate-v9keys). `=false` restores the path before, bitwise.
    bool projectionReciprocal = true;                      // projection.reciprocal (A-050): the same for the divergence, the
                                                           // correction and the RK update's pressure gradient (rounding-level)
    bool tendencyFp32 = true;                              // momentum.tendency_fp32 (A-046): the RK tendencies (Rnew, Rold) stored
                                                           // in FP32; the arithmetic stays FP64 (6e-8 relative error per
                                                           // increment); 48 of momentum's ~184 B per cell-stage fewer (A-046 record)
    bool fusedStage = true;                                // momentum.fused_stage (A-051): rhs and the RK update in one sweep over
                                                           // k planes, R written in place (FP64: the same expressions)
};

// Wall-clock seconds spent in the parts of a step (this rank), for profiling.
struct Timers {
    double rhs = 0, solve = 0, halo = 0, nut = 0, other = 0;
    double transpose = 0;   // part of solve: the Poisson solver's 4 all-to-all transposes
    double psolve = 0;      // part of solve: the Poisson solver alone (A-012: F = multigrid / FFT time per solve)
    long projections = 0;   // Poisson solves inside step() (3 per step with PressureStages::All, 1 with Last)
};

class Channel {
public:
    Channel(const core::Decomp& d, const Grid& g, Params P);

    core::VecField U;                  // velocity (staggered)
    core::Field p;                     // pressure
    core::Field nu;                    // effective viscosity, ghosts included

    void step();                       // one RK3 time step (§4)
    const core::PoissonFFT* poissonFFT() const { return poisson_.get(); }   // null with PoissonSolver::Mg
    const core::PoissonMG* poissonMG() const { return mg_.get(); }         // null with PoissonSolver::Fft
    core::PoissonMG* poissonMG() { return mg_.get(); }                     // A-061: resetCounters() after warm-up
    void project(double adt);          // U -= adt*grad(phi), p += phi, with L phi = div U / adt (§4 steps 3-4)
    void fillGhosts();                 // halos (edges included) + wall conditions for U (§2)
    void nuGhosts();                   // halos + wall condition for nu (wall value = molecular nu)
    void updateNut();                  // nu = nu_molecular + WALE nu_t (§7); U ghosts must be current
    // Start from a cell-centred velocity (e.g. OpenFOAM's): interpolate to the
    // faces (linear in y, v = 0 on the walls), then project to div U = 0.
    // Uc, Vc, Wc: interior values set; their ghosts are filled here.
    void setFromCentres(core::Field& Uc, core::Field& Vc, core::Field& Wc);
    // A-061 (A7): p was read from a restart, so it is the pressure over the step before it (time.pressure_guess=extrapolated may
    // use it as p^{n-1} at this run's second step)
    void pressureFromRestart() { pFromStep_ = true; }

    // Diagnostics; each costs one global reduction.
    double bulk();                     // volume average of u
    double bulkOf(double localSum);    // ... from this rank's sum of u dy in bulk()'s order (one all-reduce; A-032)
    double bulkNorm() const;           // ... the divisor: Nx Nz Ly
    double maxDiv();                   // max |div U| over all cells
    void divNorms(double& mx, double& rms);   // max and volume-weighted rms of |div U| over all cells
    double cfl();                      // A-063 (C1): max(pimpleFoam's per-cell Courant number, the explicit diffusion limit); needs
                                       // fresh ghosts (fillGhosts or refreshGhosts)
    void refreshGhosts();              // A-063 (C1): fillGhosts before cfl(); the next step()'s first stage then skips its own
    double kineticEnergy();
    double momentumX();
    double wallShear();                // nu * du/dy at the walls, averaged over both walls

    double force() const { return force_; }   // mean x body force over the last step
    double time() const { return t_; }
    long steps() const { return nstep_; }
    void setClock(double t, long n) { t_ = t; nstep_ = n; }   // for restarts
    const Params& params() const { return P_; }
    void setDt(double dt) { P_.dt = dt; }   // between steps only (RK3 stage 1 uses no history, A-007)
    Timers timers;

    // Local y geometry (j = -1..n1; beyond a wall: mirror images, §2).
    double yc(int j) const { return yc_[j + 1]; }   // cell centre
    double dy(int j) const { return dy_[j + 1]; }   // cell height
    double h(int j) const { return h_[j + 1]; }     // face j: distance between centres j-1 and j
    double dx() const { return dx_; }
    double dz() const { return dz_; }
    int firstV() const { return j0v_; }             // first unknown v face (1 on the bottom-wall rank)

private:
    void rhs(core::VecField& R);       // R = -convection + viscous stress (+ G), §3
    void rhs(core::VecFieldT<float>& R);   // the same, stored in FP32 (A-046, Params::tendencyFp32)
    template <bool Recip, class Sink>
    void rhsT(Sink& out);              // rhs's body (channel_rhs.cpp); Recip: A-049's reciprocals (Params::momentumReciprocal);
                                       // out.rowAt(c, j, k): where row (j, k) of component c goes; out.planeDone(k) after plane k
    void fusedStage(double gs, double zs, double a, double dt);   // A-051: rhs + RK update of stage (gam, zet) = (gs, zs) in one sweep
    void updateNutRows();              // A-034: updateNut's arithmetic by rows under omp simd (channel_sgs.cpp)
    double wlo(int j) const { return wlo_[j + 1]; } // face-j interpolation weight of cell j-1
    double whi(int j) const { return whi_[j + 1]; } // ... and of cell j

    const core::Decomp& d_;
    const Grid& g_;
    Params P_;
    double dx_, dz_;
    std::vector<double> yc_, dy_, h_, wlo_, whi_;
    int j0v_;
    bool bottom_, top_;                // this rank touches the bottom / top wall
    core::VecField Rold_, Rnew_;       // RK tendencies (empty with tendencyFp32; Rnew_ also with fusedStage)
    core::VecFieldT<float> RoldF_, RnewF_;   // A-046: the same in FP32 (allocated only with tendencyFp32; RnewF_ not with fusedStage)
    std::vector<double> fbuf_;         // A-051: R of 2 planes x 3 components (n1 rows of s1), allocated only with fusedStage
    core::Field phi_, div_;
    std::unique_ptr<core::PoissonFFT> poisson_;
    std::unique_ptr<core::PoissonMG> mg_;
    double mgLastAdt_ = 0;             // the last projection's a dt (poisson.mg_guess=scaled)
    double bulkSum_ = 0;               // A-032: this rank's bulk() sum of the velocity the last projection left
    bool ghostsFresh_ = false;         // A-063 (C1): refreshGhosts() ran and U is unchanged since (stage 0 skips fillGhosts)
    bool bulkFresh_ = false;           // ... and whether U[0] is unchanged since (step() then skips bulk()'s pass)
    double bulkGlobal_ = 0;            // A-042: the global bulk() sum of the velocity before the last projection (its x gradient
    bool bulkGlobalFresh_ = false;     // sums to zero over periodic x), summed in the solve's reduction; step() then needs none
    void pressureGuess(double dt);     // PressureStages::Last: set p to the guess used at every stage of this step
    core::Field pOld_;                 // Extrapolated: p^{n-1} (ghosts included)
    bool havePOld_ = false;            // false until the first Last step of this run (restarts start from p^n)
    bool pFromStep_ = false;           // A-061 (A7): p holds a step's pressure (a restart's), not an initial one
    bool pOldIsStep_ = false;          // A-061 (A7): pOld_ is a step's pressure, so Extrapolated may use it
    double dtA_ = 0, dtB_ = 0;         // Extrapolated: dt of the steps that produced p^n and p^{n-1}
    double force_ = 0, t_ = 0;
    long nstep_ = 0;
};

}  // namespace chan
