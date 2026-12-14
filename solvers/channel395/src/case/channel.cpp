#include "channel.hpp"
#include <cmath>
#include <cstdio>
#include "../core/comm.hpp"
#include "pressure.hpp"

namespace chan {

using core::Field;
using core::VecField;

Channel::Channel(const core::Decomp& d, const Grid& g, Params P)
    : U(d.n), p(d.n), nu(d.n, P.nu), d_(d), g_(g), P_(P),
      Rold_(P.tendencyFp32 ? std::array<int, 3>{} : d.n), Rnew_(P.tendencyFp32 || P.fusedStage ? std::array<int, 3>{} : d.n),
      RoldF_(P.tendencyFp32 ? d.n : std::array<int, 3>{}), RnewF_(P.tendencyFp32 && !P.fusedStage ? d.n : std::array<int, 3>{}),
      fbuf_(P.fusedStage ? size_t(6) * size_t(d.n[1]) * size_t(U[0].s1) : 0), phi_(d.n), div_(d.n) {   // A-061 (A6): the rows' real stride
    if (d.dims[0] != 1 && P.poissonSolver != PoissonSolver::Mg) {   // the FFT solve's transposes need whole x lines
        if (d.rank == 0) std::fprintf(stderr, "Channel: poisson.solver=fft needs 1 rank across x (an x-pencil grid)\n");
        MPI_Abort(d.comm, 1);
    }
    if (d.dims[1] != 1 && P.poissonSolver == PoissonSolver::Mg) {   // the multigrid smoother solves whole y lines
        if (d.rank == 0) std::fprintf(stderr, "Channel: poisson.solver=mg needs 1 rank across y (a px x 1 x pz grid)\n");
        MPI_Abort(d.comm, 1);
    }
    dx_ = uniformSpacing(g.ax[0], d);
    dz_ = uniformSpacing(g.ax[2], d);
    bottom_ = d.atBoundary(1, 0);
    top_ = d.atBoundary(1, 1);
    j0v_ = bottom_ ? 1 : 0;

    // Local y geometry, j = -1..n1, with mirror images beyond the walls.
    const Axis& Y = g.ax[1];
    const int n1 = d.n[1], Ny = Y.N;
    yc_.resize(n1 + 2);
    dy_.resize(n1 + 2);
    h_.assign(n1 + 2, 0.0);
    wlo_.assign(n1 + 2, 0.0);
    whi_.assign(n1 + 2, 0.0);
    for (int j = -1; j <= n1; ++j) {
        const int gj = d.off[1] + j;
        if (gj < 0) {
            yc_[j + 1] = 2 * Y.node[0] - Y.centre[0];
            dy_[j + 1] = Y.width[0];
        } else if (gj >= Ny) {
            yc_[j + 1] = 2 * Y.node[Ny] - Y.centre[Ny - 1];
            dy_[j + 1] = Y.width[Ny - 1];
        } else {
            yc_[j + 1] = Y.centre[gj];
            dy_[j + 1] = Y.width[gj];
        }
    }
    for (int j = 0; j <= n1; ++j) {
        const double yn = Y.node[d.off[1] + j];   // face j
        h_[j + 1] = yc(j) - yc(j - 1);
        wlo_[j + 1] = (yc(j) - yn) / h(j);
        whi_[j + 1] = (yn - yc(j - 1)) / h(j);
    }

    std::vector<double> a, b, c;
    pressureCoeffsY(Y, a, b, c);
    if (P_.poissonSolver == PoissonSolver::Mg) mg_ = std::make_unique<core::PoissonMG>(d, dx_, dz_, a, b, c, P_.mg);
    else poisson_ = std::make_unique<core::PoissonFFT>(d, dx_, dz_, a, b, c, P_.fft);
    nuGhosts();
}

// §2: halo exchange including edges, then the walls: mirror u and w (zero on
// the wall to second order), v = 0 on the wall faces.
void Channel::fillGhosts() {
    core::exchangeAll(U, d_);
    Field &u = U[0], &v = U[1], &w = U[2];
    const int n0 = d_.n[0], n1 = d_.n[1], n2 = d_.n[2];
    for (int k = -1; k <= n2; ++k)
        for (int i = -1; i <= n0; ++i) {
            if (bottom_) {
                u(i, -1, k) = -u(i, 0, k);
                w(i, -1, k) = -w(i, 0, k);
                v(i, 0, k) = 0.0;
                v(i, -1, k) = 0.0;
            }
            if (top_) {
                u(i, n1, k) = -u(i, n1 - 1, k);
                w(i, n1, k) = -w(i, n1 - 1, k);
                v(i, n1, k) = 0.0;
            }
        }
}

// Wall value of nu_eff = molecular nu (nu_t = 0 on the wall, §7): the ghost is
// set so that the average of the ghost and the first cell is nu.
void Channel::nuGhosts() {
    core::exchangeAll({&nu}, d_);
    const int n0 = d_.n[0], n1 = d_.n[1], n2 = d_.n[2];
    for (int k = -1; k <= n2; ++k)
        for (int i = -1; i <= n0; ++i) {
            if (bottom_) nu(i, -1, k) = 2 * P_.nu - nu(i, 0, k);
            if (top_) nu(i, n1, k) = 2 * P_.nu - nu(i, n1 - 1, k);
        }
}

// §4 steps 3-4: L phi = div(U)/adt, U -= adt * G phi, p += phi.
// A-032 (P_.projectionFused): the same arithmetic in fewer passes over memory, bitwise identical results:
//  - with multigrid the divergence is computed row by row straight into the solver's rhs (no div_ written and read back);
//  - p += phi on the interior is done in the correction loop, which already reads phi (the ghosts get it in a thin loop after);
//  - with flow-rate forcing, this rank's bulk() sum is taken row by row right after each corrected row of u is written, in
//    bulk()'s order (k, j, i), so step() can skip bulk()'s separate pass over u.
// A-042 (P_.reductionsFused, multigrid + flow-rate forcing): the bulk is summed from u BEFORE the correction instead, in the
// divergence rows (the solver's row order is bulk()'s, k then j), and the solver adds it to its last reduction, so step() needs no
// all-reduce of its own: 3 fewer per step. The correction's x gradient telescopes to 0 over periodic x, so the two sums differ
// only by rounding; phi and the correction are bitwise unchanged.
void Channel::project(double adt) {
    core::exchange(U, d_);   // the divergence needs the +1 neighbours (faces only)
    const Field &u = U[0], &v = U[1], &w = U[2];
    const int n0 = d_.n[0], n1 = d_.n[1], n2 = d_.n[2];
    const bool fused = P_.projectionFused;
    const bool redBulk = P_.reductionsFused && mg_ && P_.forcing == Forcing::FlowRate;   // A-042
    double bStar = 0;   // A-042: this rank's bulk() sum of u before the correction
    const bool rc = P_.projectionReciprocal;   // A-050 (opt-in): reciprocals instead of divisions; the else branches are main's loops
    const double idx = 1.0 / dx_, idz = 1.0 / dz_, iadt = 1.0 / adt;
    auto divRow = [&](int j, int k, double* D) {
        const bool topRow = top_ && j == n1 - 1;   // v above is the top wall: 0
        if (rc) {
            const double idy = 1.0 / dy(j);
            for (int i = 0; i < n0; ++i) {
                const double vt = topRow ? 0.0 : v(i, j + 1, k);
                D[i] = ((u(i + 1, j, k) - u(i, j, k)) * idx + (vt - v(i, j, k)) * idy + (w(i, j, k + 1) - w(i, j, k)) * idz) * iadt;
            }
        } else
        for (int i = 0; i < n0; ++i) {
            const double vt = topRow ? 0.0 : v(i, j + 1, k);
            D[i] = ((u(i + 1, j, k) - u(i, j, k)) / dx_ + (vt - v(i, j, k)) / dy(j) + (w(i, j, k + 1) - w(i, j, k)) / dz_) / adt;
        }
        if (redBulk) {
            const double* U0 = u.v.data() + u.idx(0, j, k);
            for (int i = 0; i < n0; ++i) bStar += U0[i] * dy(j);
        }
    };
    if (!(fused && mg_))
        for (int k = 0; k < n2; ++k)
            for (int j = 0; j < n1; ++j) divRow(j, k, &div_(0, j, k));
    const double ts = MPI_Wtime();
    if (mg_) {   // phi is the pressure increment over the stage: scale the previous one by the stage-length ratio
        const double gs = P_.mgGuessScaled && mgLastAdt_ > 0 ? adt / mgLastAdt_ : 1.0;
        if (fused) mg_->solve(core::PoissonMG::RowFn(divRow), phi_, gs, redBulk ? &bStar : nullptr, redBulk ? 1 : 0);
        else mg_->solve(div_, phi_, gs, redBulk ? &bStar : nullptr, redBulk ? 1 : 0);
        mgLastAdt_ = adt;
    }
    else poisson_->solve(div_, phi_);
    timers.psolve += MPI_Wtime() - ts;
    core::exchange({&phi_}, d_);
    Field &uu = U[0], &vv = U[1], &ww = U[2];
    const bool sumBulk = fused && P_.forcing == Forcing::FlowRate && !redBulk;
    double bs = 0;
    for (int k = 0; k < n2; ++k)
        for (int j = 0; j < n1; ++j) {
            if (rc) {   // A-050
                const double cx = adt * idx, cy = adt / h(j), cz = adt * idz;
                for (int i = 0; i < n0; ++i) {
                    uu(i, j, k) -= cx * (phi_(i, j, k) - phi_(i - 1, j, k));
                    if (j >= j0v_) vv(i, j, k) -= cy * (phi_(i, j, k) - phi_(i, j - 1, k));
                    ww(i, j, k) -= cz * (phi_(i, j, k) - phi_(i, j, k - 1));
                }
            } else
            for (int i = 0; i < n0; ++i) {
                uu(i, j, k) -= adt * (phi_(i, j, k) - phi_(i - 1, j, k)) / dx_;
                if (j >= j0v_) vv(i, j, k) -= adt * (phi_(i, j, k) - phi_(i, j - 1, k)) / h(j);
                ww(i, j, k) -= adt * (phi_(i, j, k) - phi_(i, j, k - 1)) / dz_;
            }
            if (fused) {
                double* P = &p(0, j, k);
                const double* F = &phi_(0, j, k);
                for (int i = 0; i < n0; ++i) P[i] += F[i];
            }
            if (sumBulk) {
                const double* U0 = &uu(0, j, k);
                for (int i = 0; i < n0; ++i) bs += U0[i] * dy(j);
            }
        }
    // p += phi everywhere, ghosts included, so p's ghosts stay current without
    // another exchange (only face ghosts are ever read).
    if (!fused)
        for (size_t n = 0; n < p.v.size(); ++n) p.v[n] += phi_.v[n];
    else   // the interior is done above; here the ghost cells: whole rows outside [0, n1) x [0, n2), else i = -1 and i = n0
        for (int k = -1; k <= n2; ++k)
            for (int j = -1; j <= n1; ++j) {
                double* P = &p(-1, j, k);
                const double* F = &phi_(-1, j, k);
                if (j < 0 || j >= n1 || k < 0 || k >= n2)
                    for (int i = 0; i < n0 + 2; ++i) P[i] += F[i];
                else {
                    P[0] += F[0];
                    P[n0 + 1] += F[n0 + 1];
                }
            }
    bulkSum_ = bs;
    bulkFresh_ = sumBulk;
    bulkGlobal_ = bStar;   // the global sum after the solve (A-042)
    bulkGlobalFresh_ = redBulk;
}

// §7: WALE (Nicoud & Ducros 1999) in OpenFOAM's form (WALE.C):
//   k = (Cw^2 D / Ck)^2 (Sd:Sd)^3 / ((S:S)^(5/2) + (Sd:Sd)^(5/4))^2 + 1e-15),  nu_t = Ck D sqrt(k),
// with S = symm(g), Sd = dev(symm(g.g)), D = cube root of the cell volume and
// g_ab = d u_b / d x_a at the cell centre. Diagonal terms come straight from
// the cell's faces; off-diagonal terms from centre values, Gauss style.
// The + 1e-15 is OpenFOAM's own WALE `small` (kb/solvers/openfoam.md §4 step 5), kept on purpose so
// that both codes run the same LES model (A-063 C2, external re-audit: rejected as a bug, orch 14 Dec).
// It is not negligible in these units: the direct form k = (Cw^2 D / Ck)^2 (Sd:Sd)^3 / den^2 would
// raise nu_t's row mean by ~6 % at the centreline and ~0.4 % over the domain (D1-395b, 60x50x48).
void Channel::updateNut() {
    if (P_.waleSimd) {   // A-034: the same arithmetic by rows, vectorised (channel_sgs.cpp); this loop stays as the reference
        updateNutRows();
        return;
    }
    const Field &u = U[0], &v = U[1], &w = U[2];
    const double dx = dx_, dz = dz_, Ck = P_.Ck, Cw = P_.Cw;
    auto uc = [&](int i, int j, int k) { return 0.5 * (u(i, j, k) + u(i + 1, j, k)); };
    auto vc = [&](int i, int j, int k) { return 0.5 * (v(i, j, k) + v(i, j + 1, k)); };
    auto wc = [&](int i, int j, int k) { return 0.5 * (w(i, j, k) + w(i, j, k + 1)); };
    for (int k = 0; k < d_.n[2]; ++k)
        for (int j = 0; j < d_.n[1]; ++j) {
            const double D = std::cbrt(dx * dy(j) * dz);
            const double cK = (Cw * Cw * D / Ck) * (Cw * Cw * D / Ck);
            for (int i = 0; i < d_.n[0]; ++i) {
                double g[3][3];
                g[0][0] = (u(i + 1, j, k) - u(i, j, k)) / dx;
                g[1][1] = (v(i, j + 1, k) - v(i, j, k)) / dy(j);
                g[2][2] = (w(i, j, k + 1) - w(i, j, k)) / dz;
                g[1][0] = ((wlo(j + 1) * uc(i, j, k) + whi(j + 1) * uc(i, j + 1, k)) -
                           (wlo(j) * uc(i, j - 1, k) + whi(j) * uc(i, j, k))) / dy(j);
                g[2][0] = (uc(i, j, k + 1) - uc(i, j, k - 1)) / (2 * dz);
                g[0][1] = (vc(i + 1, j, k) - vc(i - 1, j, k)) / (2 * dx);
                g[2][1] = (vc(i, j, k + 1) - vc(i, j, k - 1)) / (2 * dz);
                g[0][2] = (wc(i + 1, j, k) - wc(i - 1, j, k)) / (2 * dx);
                g[1][2] = ((wlo(j + 1) * wc(i, j, k) + whi(j + 1) * wc(i, j + 1, k)) -
                           (wlo(j) * wc(i, j - 1, k) + whi(j) * wc(i, j, k))) / dy(j);
                double g2[3][3], S2 = 0, Sd2 = 0;
                for (int a = 0; a < 3; ++a)
                    for (int b = 0; b < 3; ++b) {
                        g2[a][b] = g[a][0] * g[0][b] + g[a][1] * g[1][b] + g[a][2] * g[2][b];
                        const double s = 0.5 * (g[a][b] + g[b][a]);
                        S2 += s * s;
                    }
                const double tr3 = (g2[0][0] + g2[1][1] + g2[2][2]) / 3.0;
                for (int a = 0; a < 3; ++a)
                    for (int b = 0; b < 3; ++b) {
                        const double sd = 0.5 * (g2[a][b] + g2[b][a]) - (a == b ? tr3 : 0.0);
                        Sd2 += sd * sd;
                    }
                const double den = S2 * S2 * std::sqrt(S2) + Sd2 * std::sqrt(std::sqrt(Sd2));   // S2^(5/2) + Sd2^(5/4)
                const double kSgs = cK * Sd2 * Sd2 * Sd2 / (den * den + 1e-15);
                nu(i, j, k) = P_.nu + Ck * D * std::sqrt(kSgs);
            }
        }
}

// O-016: the pressure every stage of a Last step uses explicitly (the projection at the end then adds phi to it).
//   Previous      p^n (Le & Moin 1991): nothing to do, p already holds it.
//   Extrapolated  p^n + r (p^n - p^{n-1}), r = (dt^n + dt) / (dt^{n-1} + dt^n): linear in time between step midpoints, since p^n
//                 is the pressure over step n. The first step of a run has no p^{n-1} and uses p^n. A-061 (A7): so does the second
//                 one of a fresh start, whose p^{n-1} would be the initial pressure (0 from setFromCentres or laminar), not a step's;
//                 after a restart p is the last step's pressure (pressureFromRestart), so the second step extrapolates.
//   Zero          0: the projection then returns the whole pressure (non-incremental).
// Elementwise over the whole array, ghosts included, so p's ghosts stay as current as p^n's were (see project()).
void Channel::pressureGuess(double dt) {
    if (P_.pressureGuess == PressureGuess::Zero) {
        p.v.assign(p.v.size(), 0.0);
    } else if (P_.pressureGuess == PressureGuess::Extrapolated) {
        if (!havePOld_) {
            pOld_ = p;
            havePOld_ = true;
            pOldIsStep_ = pFromStep_;
            dtA_ = dtB_ = dt;
            return;
        }
        if (!pOldIsStep_) {   // A-061 (A7): pOld_ is the initial pressure, not a step's: p^n only, and p^n becomes p^{n-1}
            pOld_ = p;
            pOldIsStep_ = true;
            return;
        }
        const double r = (dtA_ + dt) / (dtB_ + dtA_);
        for (size_t n = 0; n < p.v.size(); ++n) {
            const double pn = p.v[n];
            p.v[n] = pn + r * (pn - pOld_.v[n]);
            pOld_.v[n] = pn;
        }
    }
}

// §4: low-storage RK3 (Spalart, Moser & Rogers 1991) with a projection per substep, or with time.pressure_stages=last
// (O-016, Le & Moin 1991) one projection at the end of the step. The stage weights a_s = gam + zet sum to 1, so the explicit
// gradient terms add dt grad(p_guess) over the step, and the final projection with adt = dt makes p^{n+1} = p_guess + phi the
// pressure over the step. The velocity it removes is the whole step's divergence (a projection does not depend on adt).
void Channel::step() {
    static const double gam[3] = {8.0 / 15, 5.0 / 12, 3.0 / 4};
    static const double zet[3] = {0.0, -17.0 / 60, -5.0 / 12};
    const double dt = P_.dt;
    const int n0 = d_.n[0], n1 = d_.n[1], n2 = d_.n[2];
    double shiftSum = 0;
    const bool last = P_.pressureStages == PressureStages::Last;
    if (last) pressureGuess(dt);
    for (int s = 0; s < 3; ++s) {
        const double a = gam[s] + zet[s];
        bulkFresh_ = false;   // A-032: only a projection in this stage makes bulkSum_ current (init's project() included)
        bulkGlobalFresh_ = false;   // A-042: likewise bulkGlobal_
        double t0 = MPI_Wtime();
        if (!(s == 0 && ghostsFresh_)) fillGhosts();   // A-063 (C1): refreshGhosts() just filled them for cfl(); U is unchanged
        ghostsFresh_ = false;
        double t1 = MPI_Wtime();
        timers.halo += t1 - t0;
        if (s == 0 && P_.les) {   // nu_t once per step, from the start-of-step velocity
            updateNut();
            double t2 = MPI_Wtime();
            nuGhosts();
            timers.nut += t2 - t1;
            timers.halo += MPI_Wtime() - t2;
            t1 = MPI_Wtime();
        }
        if (P_.fusedStage) {   // A-051 (opt-in): rhs and the update below in one sweep (channel_rhs.cpp)
            fusedStage(gam[s], zet[s], a, dt);
            timers.rhs += MPI_Wtime() - t1;
        } else {
            const bool f32 = P_.tendencyFp32;   // A-046 (opt-in): the tendencies stored in FP32, the arithmetic below still FP64
            if (f32) rhs(RnewF_);
            else rhs(Rnew_);
            timers.rhs += MPI_Wtime() - t1;
            t1 = MPI_Wtime();
            Field &u = U[0], &v = U[1], &w = U[2];
            const bool rc = P_.projectionReciprocal;   // A-050 (opt-in): the pressure gradient by reciprocals; else main's loop
            // The RK update over either tendency pair (Rnew_/Rold_ by default, RnewF_/RoldF_ with A-046's key); a float is promoted
            // to double in gam[s] * R, so the expressions are main's, term for term.
            auto update = [&](auto& Rn, auto& Ro) {
                for (int k = 0; k < n2; ++k)
                    for (int j = 0; j < n1; ++j) {
                        if (rc) {
                            const double gx = a * dt / dx_, gy = a * dt / h(j), gz = a * dt / dz_;
                            for (int i = 0; i < n0; ++i) {
                                u(i, j, k) += dt * (gam[s] * Rn[0](i, j, k) + zet[s] * Ro[0](i, j, k)) - gx * (p(i, j, k) - p(i - 1, j, k));
                                if (j >= j0v_)
                                    v(i, j, k) += dt * (gam[s] * Rn[1](i, j, k) + zet[s] * Ro[1](i, j, k)) - gy * (p(i, j, k) - p(i, j - 1, k));
                                w(i, j, k) += dt * (gam[s] * Rn[2](i, j, k) + zet[s] * Ro[2](i, j, k)) - gz * (p(i, j, k) - p(i, j, k - 1));
                            }
                        } else
                        for (int i = 0; i < n0; ++i) {
                            u(i, j, k) += dt * (gam[s] * Rn[0](i, j, k) + zet[s] * Ro[0](i, j, k)) -
                                          a * dt * (p(i, j, k) - p(i - 1, j, k)) / dx_;
                            if (j >= j0v_)
                                v(i, j, k) += dt * (gam[s] * Rn[1](i, j, k) + zet[s] * Ro[1](i, j, k)) -
                                              a * dt * (p(i, j, k) - p(i, j - 1, k)) / h(j);
                            w(i, j, k) += dt * (gam[s] * Rn[2](i, j, k) + zet[s] * Ro[2](i, j, k)) -
                                          a * dt * (p(i, j, k) - p(i, j, k - 1)) / dz_;
                        }
                    }
            };
            if (f32) {
                update(RnewF_, RoldF_);
                std::swap(RoldF_, RnewF_);
            } else {
                update(Rnew_, Rold_);
                std::swap(Rold_, Rnew_);
            }
            timers.other += MPI_Wtime() - t1;
        }
        if (!last || s == 2) {
            t1 = MPI_Wtime();
            const double tr0 = poisson_ ? poisson_->transposeSeconds() : 0.0;
            project(last ? dt : a * dt);
            timers.solve += MPI_Wtime() - t1;
            if (poisson_) timers.transpose += poisson_->transposeSeconds() - tr0;
            ++timers.projections;
        }
        if (P_.forcing == Forcing::FlowRate) {   // §4 step 5: uniform shift keeps div U = 0
            // A-032: if this stage projected, project() already summed bulk()'s terms in bulk()'s order
            const double shift = P_.Ubar - (bulkGlobalFresh_ ? bulkGlobal_ / bulkNorm()
                                                             : (bulkFresh_ ? bulkOf(bulkSum_) : bulk()));
            bulkFresh_ = false;
            bulkGlobalFresh_ = false;
            for (double& x : U[0].v) x += shift;
            shiftSum += shift;
        }
    }
    if (last) {
        dtB_ = dtA_;
        dtA_ = dt;
    }
    force_ = (P_.forcing == Forcing::FlowRate) ? shiftSum / dt : (P_.forcing == Forcing::Gradient ? P_.G : 0.0);
    t_ += dt;
    ++nstep_;
}

double Channel::bulk() {
    double s = 0;
    for (int k = 0; k < d_.n[2]; ++k)
        for (int j = 0; j < d_.n[1]; ++j)
            for (int i = 0; i < d_.n[0]; ++i) s += U[0](i, j, k) * dy(j);
    return bulkOf(s);
}

double Channel::bulkOf(double localSum) {
    return core::gSum(localSum, d_) / bulkNorm();
}

double Channel::bulkNorm() const {
    return double(g_.ax[0].N) * g_.ax[2].N * g_.ax[1].length;
}

double Channel::maxDiv() {
    double m, r;
    divNorms(m, r);
    return m;
}

// The rms weights each cell by its volume (dy(j); dx, dz are uniform), as bulk() does.
void Channel::divNorms(double& mx, double& rms) {
    core::exchange(U, d_);
    const Field &u = U[0], &v = U[1], &w = U[2];
    double m = 0, s = 0;
    for (int k = 0; k < d_.n[2]; ++k)
        for (int j = 0; j < d_.n[1]; ++j)
            for (int i = 0; i < d_.n[0]; ++i) {
                const double vt = (top_ && j == d_.n[1] - 1) ? 0.0 : v(i, j + 1, k);
                const double dv = (u(i + 1, j, k) - u(i, j, k)) / dx_ + (vt - v(i, j, k)) / dy(j) +
                                  (w(i, j, k + 1) - w(i, j, k)) / dz_;
                m = std::max(m, std::fabs(dv));
                s += dv * dv * dy(j);
            }
    mx = core::gMax(m, d_);
    rms = std::sqrt(core::gSum(s, d_) / (double(g_.ax[0].N) * g_.ax[2].N * g_.ax[1].length));
}

// A-063 (C1, external re-audit). (a) pimpleFoam's Courant number (kb/solvers/openfoam.md §4 step 6: dt/2 max over cells of the sum
// of |flux| over the cell's faces / its volume): per cell, (|u_{i-1/2}| + |u_{i+1/2}|) / (2 dx) + (|v_{j-1/2}| + |v_{j+1/2}|) / (2 dy_j)
// + (|w_{k-1/2}| + |w_{k+1/2}|) / (2 dz), v = 0 on the walls. Before, each face's velocity was divided by the size of the cell above
// it only, so in y the lower half was under-counted and the upper half over-counted by the grading (1.104 per cell; on a D1 field
// 0.998 against 1.072 for the same field mirrored). (b) The viscous terms are explicit (RK3, stable on the negative real axis to
// |z| <= 2.51): the result is the larger of (a) and dt max nu_eff (4/dx^2 + 4/dy_j^2 + 4/dz^2) / 2.51, so the diffusion limit acts
// only where it would bind (at the scorecard point it is ~0.1). Reads the faces above each cell: needs fresh ghosts.
double Channel::cfl() {
    double m[2] = {0, 0};
    const double kRk3 = 2.51;
    for (int k = 0; k < d_.n[2]; ++k)
        for (int j = 0; j < d_.n[1]; ++j) {
            const double dyj = dy(j), lap = 4.0 / (dx_ * dx_) + 4.0 / (dyj * dyj) + 4.0 / (dz_ * dz_);
            for (int i = 0; i < d_.n[0]; ++i) {
                const double c = (std::fabs(U[0](i, j, k)) + std::fabs(U[0](i + 1, j, k))) / (2 * dx_) +
                                 (std::fabs(U[1](i, j, k)) + std::fabs(U[1](i, j + 1, k))) / (2 * dyj) +
                                 (std::fabs(U[2](i, j, k)) + std::fabs(U[2](i, j, k + 1))) / (2 * dz_);
                m[0] = std::max(m[0], c);
                m[1] = std::max(m[1], nu(i, j, k) * lap / kRk3);
            }
        }
    core::gMaxN(m, 2, d_);
    return P_.dt * std::max(m[0], m[1]);
}

void Channel::refreshGhosts() {
    const double t0 = MPI_Wtime();
    fillGhosts();
    timers.halo += MPI_Wtime() - t0;
    ghostsFresh_ = true;
}

double Channel::kineticEnergy() {
    double e = 0;
    for (int k = 0; k < d_.n[2]; ++k)
        for (int j = 0; j < d_.n[1]; ++j)
            for (int i = 0; i < d_.n[0]; ++i) {
                const double u = U[0](i, j, k), v = U[1](i, j, k), w = U[2](i, j, k);
                e += 0.5 * (u * u + w * w) * dy(j) + (j >= j0v_ ? 0.5 * v * v * h(j) : 0.0);
            }
    return core::gSum(e * dx_ * dz_, d_);
}

double Channel::momentumX() {
    double s = 0;
    for (int k = 0; k < d_.n[2]; ++k)
        for (int j = 0; j < d_.n[1]; ++j)
            for (int i = 0; i < d_.n[0]; ++i) s += U[0](i, j, k) * dy(j);
    return core::gSum(s * dx_ * dz_, d_);
}

void Channel::setFromCentres(Field& Uc, Field& Vc, Field& Wc) {
    core::exchangeAll({&Uc, &Vc, &Wc}, d_);
    for (int k = 0; k < d_.n[2]; ++k)
        for (int j = 0; j < d_.n[1]; ++j)
            for (int i = 0; i < d_.n[0]; ++i) {
                U[0](i, j, k) = 0.5 * (Uc(i - 1, j, k) + Uc(i, j, k));
                U[1](i, j, k) = (j < j0v_) ? 0.0 : wlo(j) * Vc(i, j - 1, k) + whi(j) * Vc(i, j, k);
                U[2](i, j, k) = 0.5 * (Wc(i, j, k - 1) + Wc(i, j, k));
            }
    project(1.0);
    p.v.assign(p.v.size(), 0.0);   // the projection's phi is not a pressure
    havePOld_ = false;             // A-061 (A7): nor is anything held as p^{n-1}: the Extrapolated guess starts again
    pFromStep_ = false;
    if (P_.forcing == Forcing::FlowRate) {
        const double shift = P_.Ubar - bulk();
        for (double& x : U[0].v) x += shift;
    }
}

// Mean wall shear stress nu * du/dy over both walls (u = 0 on the wall, the
// first u sits half a cell away).
double Channel::wallShear() {
    double s[2] = {0, 0};
    const int n1 = d_.n[1];
    for (int k = 0; k < d_.n[2]; ++k)
        for (int i = 0; i < d_.n[0]; ++i) {
            if (bottom_) { s[0] += P_.nu * U[0](i, 0, k) / (0.5 * dy(0)); s[1] += 1; }
            if (top_) { s[0] += P_.nu * U[0](i, n1 - 1, k) / (0.5 * dy(n1 - 1)); s[1] += 1; }
        }
    core::gSumN(s, 2, d_);
    return s[0] / s[1];
}

}  // namespace chan
