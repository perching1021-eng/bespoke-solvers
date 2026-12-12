#include "channel.hpp"
#include <cmath>
#include <cstdio>
#include "../core/comm.hpp"
#include "pressure.hpp"

namespace chan {

using core::Field;
using core::VecField;

Channel::Channel(const core::Decomp& d, const Grid& g, Params P)
    : U(d.n), p(d.n), nu(d.n, P.nu), d_(d), g_(g), P_(P), Rold_(d.n), Rnew_(d.n), phi_(d.n), div_(d.n) {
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

// §3: R = -(convection) + (divergence of the viscous stress) (+ G for u).
// Ghosts of U and nu must be current (fillGhosts, nuGhosts).
//
// Convection is symmetry-preserving (Verstappen & Veldman 2003), so it conserves kinetic energy
// on the graded y axis too, not only on uniform grids (A-001). Two rules:
//  - the CONVECTED velocity at a control-volume face is the plain average of its two neighbours,
//    never the distance-weighted interpolation (wlo/whi);
//  - the CONVECTING velocity through a face of the v control volume (height h(j), between the
//    centres j-1 and j) is the flux average of the two cells it overlaps,
//    (dy(j-1) u_{j-1} + dy(j) u_j) / (2 h(j)), so discrete continuity holds on that volume.
// With distance weights instead, the inviscid energy error at the case grading (10.7) is +1.9%
// and does not shrink with dt (tests/run_tests.sh m3-inv-g).
void Channel::rhs(VecField& R) {
    const Field &u = U[0], &v = U[1], &w = U[2];
    const double dx = dx_, dz = dz_;
    const double G = (P_.forcing == Forcing::Gradient) ? P_.G : 0.0;
    const int n0 = d_.n[0], n1 = d_.n[1], n2 = d_.n[2];
    const long s1 = u.s1, s2 = u.s2;   // every field here has the same shape and ghosts

    // A-005: one row (j, k) at a time, through raw row pointers, with u, v and w in separate i loops under `omp simd` (before,
    // one loop computed all three and did not vectorise). The expressions are those of the original loop, term for term, so
    // the results do not change. Offsets (a, b, c) are relative to the row: f(i + a, j + b, k + c) = F[i + a + b s1 + c s2].
    for (int k = 0; k < n2; ++k)
        for (int j = 0; j < n1; ++j) {
            const long o = u.idx(0, j, k);
            const double* __restrict pu = u.v.data() + o;
            const double* __restrict pv = v.v.data() + o;
            const double* __restrict pw = w.v.data() + o;
            const double* __restrict pn = nu.v.data() + o;
            double* __restrict r0 = R[0].v.data() + o;
            double* __restrict r1 = R[1].v.data() + o;
            double* __restrict r2 = R[2].v.data() + o;
            auto at = [&](const double* f, int i, int a, int b, int c) { return f[i + a + b * s1 + c * s2]; };
            // nu at cell edges: average of the 4 surrounding centres (linear weights in y); b, c: the edge's face offsets
            auto nuXY = [&](int i, int b) {   // edge at x-face i, y-face j + b, centre k
                return 0.5 * (wlo(j + b) * (at(pn, i, -1, b - 1, 0) + at(pn, i, 0, b - 1, 0)) +
                              whi(j + b) * (at(pn, i, -1, b, 0) + at(pn, i, 0, b, 0)));
            };
            auto nuXZ = [&](int i, int c) {   // edge at x-face i, centre j, z-face k + c
                return 0.25 * (at(pn, i, -1, 0, c - 1) + at(pn, i, 0, 0, c - 1) + at(pn, i, -1, 0, c) + at(pn, i, 0, 0, c));
            };
            auto nuYZ = [&](int i, int b, int c) {   // edge at centre i, y-face j + b, z-face k + c
                return 0.5 * (wlo(j + b) * (at(pn, i, 0, b - 1, c - 1) + at(pn, i, 0, b - 1, c)) +
                              whi(j + b) * (at(pn, i, 0, b, c - 1) + at(pn, i, 0, b, c)));
            };
            // Shear stresses at the edges (each used by two momentum equations).
            auto tauXY = [&](int i, int b, int c) {   // x-face i, y-face j + b, centre k + c
                (void)c;
                return nuXY(i, b) * ((at(pu, i, 0, b, 0) - at(pu, i, 0, b - 1, 0)) / h(j + b) +
                                     (at(pv, i, 0, b, 0) - at(pv, i, -1, b, 0)) / dx);
            };
            auto tauXZ = [&](int i, int c) {   // x-face i, centre j, z-face k + c
                return nuXZ(i, c) * ((at(pu, i, 0, 0, c) - at(pu, i, 0, 0, c - 1)) / dz + (at(pw, i, 0, 0, c) - at(pw, i, -1, 0, c)) / dx);
            };
            auto tauYZ = [&](int i, int b, int c) {   // centre i, y-face j + b, z-face k + c
                return nuYZ(i, b, c) * ((at(pv, i, 0, b, c) - at(pv, i, 0, b, c - 1)) / dz +
                                        (at(pw, i, 0, b, c) - at(pw, i, 0, b - 1, c)) / h(j + b));
            };
            const double dyj = dy(j), dyjm = dy(j - 1), hj = h(j);
            // ---------- u at (x-face i, centre j, centre k)
#pragma omp simd
            for (int i = 0; i < n0; ++i) {
                const double ua = 0.5 * (at(pu, i, 0, 0, 0) + at(pu, i, 1, 0, 0)), ub = 0.5 * (at(pu, i, -1, 0, 0) + at(pu, i, 0, 0, 0));
                const double cx = (ua * ua - ub * ub) / dx;
                const double cy = (0.5 * (at(pv, i, -1, 1, 0) + at(pv, i, 0, 1, 0)) * 0.5 * (at(pu, i, 0, 0, 0) + at(pu, i, 0, 1, 0)) -
                                   0.5 * (at(pv, i, -1, 0, 0) + at(pv, i, 0, 0, 0)) * 0.5 * (at(pu, i, 0, -1, 0) + at(pu, i, 0, 0, 0))) / dyj;
                const double cz = (0.5 * (at(pw, i, -1, 0, 1) + at(pw, i, 0, 0, 1)) * 0.5 * (at(pu, i, 0, 0, 0) + at(pu, i, 0, 0, 1)) -
                                   0.5 * (at(pw, i, -1, 0, 0) + at(pw, i, 0, 0, 0)) * 0.5 * (at(pu, i, 0, 0, -1) + at(pu, i, 0, 0, 0))) / dz;
                const double txxA = 2 * at(pn, i, 0, 0, 0) * (at(pu, i, 1, 0, 0) - at(pu, i, 0, 0, 0)) / dx;
                const double txxB = 2 * at(pn, i, -1, 0, 0) * (at(pu, i, 0, 0, 0) - at(pu, i, -1, 0, 0)) / dx;
                const double visc = (txxA - txxB) / dx + (tauXY(i, 1, 0) - tauXY(i, 0, 0)) / dyj + (tauXZ(i, 1) - tauXZ(i, 0)) / dz;
                r0[i] = -(cx + cy + cz) + visc + G;
            }
            // ---------- v at (centre i, y-face j, centre k); wall faces stay 0
            if (j >= j0v_) {
                const double qa = dyjm / (2 * hj), qb = dyj / (2 * hj);   // flux average
#pragma omp simd
                for (int i = 0; i < n0; ++i) {
                    const double cx = ((qa * at(pu, i, 1, -1, 0) + qb * at(pu, i, 1, 0, 0)) * 0.5 * (at(pv, i, 0, 0, 0) + at(pv, i, 1, 0, 0)) -
                                       (qa * at(pu, i, 0, -1, 0) + qb * at(pu, i, 0, 0, 0)) * 0.5 * (at(pv, i, -1, 0, 0) + at(pv, i, 0, 0, 0))) / dx;
                    const double va = 0.5 * (at(pv, i, 0, 0, 0) + at(pv, i, 0, 1, 0)), vb = 0.5 * (at(pv, i, 0, -1, 0) + at(pv, i, 0, 0, 0));
                    const double cy = (va * va - vb * vb) / hj;
                    const double cz = ((qa * at(pw, i, 0, -1, 1) + qb * at(pw, i, 0, 0, 1)) * 0.5 * (at(pv, i, 0, 0, 0) + at(pv, i, 0, 0, 1)) -
                                       (qa * at(pw, i, 0, -1, 0) + qb * at(pw, i, 0, 0, 0)) * 0.5 * (at(pv, i, 0, 0, -1) + at(pv, i, 0, 0, 0))) / dz;
                    const double tyyA = 2 * at(pn, i, 0, 0, 0) * (at(pv, i, 0, 1, 0) - at(pv, i, 0, 0, 0)) / dyj;
                    const double tyyB = 2 * at(pn, i, 0, -1, 0) * (at(pv, i, 0, 0, 0) - at(pv, i, 0, -1, 0)) / dyjm;
                    const double visc = (tauXY(i + 1, 0, 0) - tauXY(i, 0, 0)) / dx + (tyyA - tyyB) / hj + (tauYZ(i, 0, 1) - tauYZ(i, 0, 0)) / dz;
                    r1[i] = -(cx + cy + cz) + visc;
                }
            } else {
                for (int i = 0; i < n0; ++i) r1[i] = 0.0;
            }
            // ---------- w at (centre i, centre j, z-face k)
#pragma omp simd
            for (int i = 0; i < n0; ++i) {
                const double cx = (0.5 * (at(pu, i, 1, 0, -1) + at(pu, i, 1, 0, 0)) * 0.5 * (at(pw, i, 0, 0, 0) + at(pw, i, 1, 0, 0)) -
                                   0.5 * (at(pu, i, 0, 0, -1) + at(pu, i, 0, 0, 0)) * 0.5 * (at(pw, i, -1, 0, 0) + at(pw, i, 0, 0, 0))) / dx;
                const double cy = (0.5 * (at(pv, i, 0, 1, -1) + at(pv, i, 0, 1, 0)) * 0.5 * (at(pw, i, 0, 0, 0) + at(pw, i, 0, 1, 0)) -
                                   0.5 * (at(pv, i, 0, 0, -1) + at(pv, i, 0, 0, 0)) * 0.5 * (at(pw, i, 0, -1, 0) + at(pw, i, 0, 0, 0))) / dyj;
                const double wa = 0.5 * (at(pw, i, 0, 0, 0) + at(pw, i, 0, 0, 1)), wb = 0.5 * (at(pw, i, 0, 0, -1) + at(pw, i, 0, 0, 0));
                const double cz = (wa * wa - wb * wb) / dz;
                const double tzzA = 2 * at(pn, i, 0, 0, 0) * (at(pw, i, 0, 0, 1) - at(pw, i, 0, 0, 0)) / dz;
                const double tzzB = 2 * at(pn, i, 0, 0, -1) * (at(pw, i, 0, 0, 0) - at(pw, i, 0, 0, -1)) / dz;
                const double visc = (tauXZ(i + 1, 0) - tauXZ(i, 0)) / dx + (tauYZ(i, 1, 0) - tauYZ(i, 0, 0)) / dyj + (tzzA - tzzB) / dz;
                r2[i] = -(cx + cy + cz) + visc;
            }
        }
}

// §4 steps 3-4: L phi = div(U)/adt, U -= adt * G phi, p += phi.
void Channel::project(double adt) {
    core::exchange(U, d_);   // the divergence needs the +1 neighbours (faces only)
    const Field &u = U[0], &v = U[1], &w = U[2];
    const int n0 = d_.n[0], n1 = d_.n[1], n2 = d_.n[2];
    for (int k = 0; k < n2; ++k)
        for (int j = 0; j < n1; ++j) {
            const bool topRow = top_ && j == n1 - 1;   // v above is the top wall: 0
            for (int i = 0; i < n0; ++i) {
                const double vt = topRow ? 0.0 : v(i, j + 1, k);
                div_(i, j, k) = ((u(i + 1, j, k) - u(i, j, k)) / dx_ + (vt - v(i, j, k)) / dy(j) +
                                 (w(i, j, k + 1) - w(i, j, k)) / dz_) / adt;
            }
        }
    const double ts = MPI_Wtime();
    if (mg_) {   // phi is the pressure increment over the stage: scale the previous one by the stage-length ratio
        mg_->solve(div_, phi_, P_.mgGuessScaled && mgLastAdt_ > 0 ? adt / mgLastAdt_ : 1.0);
        mgLastAdt_ = adt;
    }
    else poisson_->solve(div_, phi_);
    timers.psolve += MPI_Wtime() - ts;
    core::exchange({&phi_}, d_);
    Field &uu = U[0], &vv = U[1], &ww = U[2];
    for (int k = 0; k < n2; ++k)
        for (int j = 0; j < n1; ++j)
            for (int i = 0; i < n0; ++i) {
                uu(i, j, k) -= adt * (phi_(i, j, k) - phi_(i - 1, j, k)) / dx_;
                if (j >= j0v_) vv(i, j, k) -= adt * (phi_(i, j, k) - phi_(i, j - 1, k)) / h(j);
                ww(i, j, k) -= adt * (phi_(i, j, k) - phi_(i, j, k - 1)) / dz_;
            }
    // p += phi everywhere, ghosts included, so p's ghosts stay current without
    // another exchange (only face ghosts are ever read).
    for (size_t n = 0; n < p.v.size(); ++n) p.v[n] += phi_.v[n];
}

// §7: WALE (Nicoud & Ducros 1999) in OpenFOAM's form (WALE.C):
//   k = (Cw^2 D / Ck)^2 (Sd:Sd)^3 / ((S:S)^(5/2) + (Sd:Sd)^(5/4))^2 + 1e-15),  nu_t = Ck D sqrt(k),
// with S = symm(g), Sd = dev(symm(g.g)), D = cube root of the cell volume and
// g_ab = d u_b / d x_a at the cell centre. Diagonal terms come straight from
// the cell's faces; off-diagonal terms from centre values, Gauss style.
void Channel::updateNut() {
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
//                 is the pressure over step n. The first step of a run has no p^{n-1} and uses p^n.
//   Zero          0: the projection then returns the whole pressure (non-incremental).
// Elementwise over the whole array, ghosts included, so p's ghosts stay as current as p^n's were (see project()).
void Channel::pressureGuess(double dt) {
    if (P_.pressureGuess == PressureGuess::Zero) {
        p.v.assign(p.v.size(), 0.0);
    } else if (P_.pressureGuess == PressureGuess::Extrapolated) {
        if (!havePOld_) {
            pOld_ = p;
            havePOld_ = true;
            dtA_ = dtB_ = dt;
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
        double t0 = MPI_Wtime();
        fillGhosts();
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
        rhs(Rnew_);
        timers.rhs += MPI_Wtime() - t1;
        t1 = MPI_Wtime();
        Field &u = U[0], &v = U[1], &w = U[2];
        for (int k = 0; k < n2; ++k)
            for (int j = 0; j < n1; ++j)
                for (int i = 0; i < n0; ++i) {
                    u(i, j, k) += dt * (gam[s] * Rnew_[0](i, j, k) + zet[s] * Rold_[0](i, j, k)) -
                                  a * dt * (p(i, j, k) - p(i - 1, j, k)) / dx_;
                    if (j >= j0v_)
                        v(i, j, k) += dt * (gam[s] * Rnew_[1](i, j, k) + zet[s] * Rold_[1](i, j, k)) -
                                      a * dt * (p(i, j, k) - p(i, j - 1, k)) / h(j);
                    w(i, j, k) += dt * (gam[s] * Rnew_[2](i, j, k) + zet[s] * Rold_[2](i, j, k)) -
                                  a * dt * (p(i, j, k) - p(i, j, k - 1)) / dz_;
                }
        std::swap(Rold_, Rnew_);
        timers.other += MPI_Wtime() - t1;
        if (!last || s == 2) {
            t1 = MPI_Wtime();
            const double tr0 = poisson_ ? poisson_->transposeSeconds() : 0.0;
            project(last ? dt : a * dt);
            timers.solve += MPI_Wtime() - t1;
            if (poisson_) timers.transpose += poisson_->transposeSeconds() - tr0;
            ++timers.projections;
        }
        if (P_.forcing == Forcing::FlowRate) {   // §4 step 5: uniform shift keeps div U = 0
            const double shift = P_.Ubar - bulk();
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
    return core::gSum(s, d_) / (double(g_.ax[0].N) * g_.ax[2].N * g_.ax[1].length);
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

double Channel::cfl() {
    double m = 0;
    for (int k = 0; k < d_.n[2]; ++k)
        for (int j = 0; j < d_.n[1]; ++j)
            for (int i = 0; i < d_.n[0]; ++i)
                m = std::max(m, std::fabs(U[0](i, j, k)) / dx_ + std::fabs(U[1](i, j, k)) / dy(j) +
                                    std::fabs(U[2](i, j, k)) / dz_);
    return P_.dt * core::gMax(m, d_);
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
