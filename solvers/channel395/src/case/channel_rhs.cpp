// Channel::rhs, in its own translation unit so the build can give it its own flags (A-005): GCC compiles this file with
// -fno-tree-pre (see CMakeLists.txt). With PRE on, GCC keeps the third of the three `omp simd` loops scalar ("latch block not
// empty"); with it off all three vectorise. PRE off for the whole solver would slow WALE (updateNut) by ~24 %, hence one file.
#include "channel.hpp"

namespace chan {

using core::Field;
using core::VecField;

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

}  // namespace chan
