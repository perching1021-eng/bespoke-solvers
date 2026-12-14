// Channel::rhs, in its own translation unit so the build can give it its own flags (A-005): GCC compiles this file with
// -fno-tree-pre (see CMakeLists.txt). With PRE on, GCC keeps the third of the three `omp simd` loops scalar ("latch block not
// empty"); with it off all three vectorise. PRE off for the whole solver would slow WALE (updateNut) by ~24 %, hence one file.
#include "channel.hpp"
#include <type_traits>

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
//
// A-049 (opt-in `momentum.reciprocal`): with Recip, every division by a row-invariant length (dx, dz, dy(j), dy(j-1), h(j), h(j+1))
// becomes a multiplication by its reciprocal, computed once per call or row. The 48 divisions per cell are the kernel's bound on x86
// (vdivpd: ~2 cycles per element; A-005 measured 22 ns per cell per stage, compute-bound). A rounding-level change (<= 1 ulp per
// operation). Without it (the default) the expressions below are the original ones, term for term: rhsT<false> is main's rhs.
//
// A-046 (opt-in `momentum.tendency_fp32`): RT = float stores R in FP32 (one rounding per value, after the FP64 arithmetic below), halving
// the bytes of its write here and of its two reads in step()'s RK update. RT = double is the default: RT(x) is then x, bitwise.
namespace {
// A-051: where rhsT puts row (j, k) of component c (rowAt), and what runs once plane k is complete (planeDone). RT is the stored type.
template <class RT_, class RowFn, class DoneFn>
struct RowSink {
    using RT = RT_;
    RowFn rowAt;
    DoneFn planeDone;
};
template <class RT, class RowFn, class DoneFn>
RowSink<RT, RowFn, DoneFn> rowSink(RowFn r, DoneFn d) { return {r, d}; }

// The default: rows straight into R's own storage (main's rhs).
template <class RT>
auto fieldSink(core::VecFieldT<RT>& R) {
    return rowSink<RT>([&R](int c, int j, int k) { return R[c].v.data() + R[c].idx(0, j, k); }, [](int) {});
}
}  // namespace

void Channel::rhs(VecField& R) {
    auto out = fieldSink(R);
    if (P_.momentumReciprocal) rhsT<true>(out);
    else rhsT<false>(out);
}

void Channel::rhs(core::VecFieldT<float>& R) {
    auto out = fieldSink(R);
    if (P_.momentumReciprocal) rhsT<true>(out);
    else rhsT<false>(out);
}

template <bool Recip, class Sink>
void Channel::rhsT(Sink& out) {
    using RT = typename Sink::RT;
    const Field &u = U[0], &v = U[1], &w = U[2];
    const double dx = dx_, dz = dz_;
    const double idx = 1.0 / dx, idz = 1.0 / dz;
    auto Dx = [&](double a) { if constexpr (Recip) return a * idx; else return a / dx; };
    auto Dz = [&](double a) { if constexpr (Recip) return a * idz; else return a / dz; };
    const double G = (P_.forcing == Forcing::Gradient) ? P_.G : 0.0;
    const int n0 = d_.n[0], n1 = d_.n[1], n2 = d_.n[2];
    const long s1 = u.s1, s2 = u.s2;   // every field here has the same shape and ghosts

    // A-005: one row (j, k) at a time, through raw row pointers, with u, v and w in separate i loops under `omp simd` (before,
    // one loop computed all three and did not vectorise). The expressions are those of the original loop, term for term, so
    // the results do not change. Offsets (a, b, c) are relative to the row: f(i + a, j + b, k + c) = F[i + a + b s1 + c s2].
    for (int k = 0; k < n2; ++k) {
        for (int j = 0; j < n1; ++j) {
            const long o = u.idx(0, j, k);
            const double* __restrict pu = u.v.data() + o;
            const double* __restrict pv = v.v.data() + o;
            const double* __restrict pw = w.v.data() + o;
            const double* __restrict pn = nu.v.data() + o;
            RT* __restrict r0 = out.rowAt(0, j, k);
            RT* __restrict r1 = out.rowAt(1, j, k);
            RT* __restrict r2 = out.rowAt(2, j, k);
            auto at = [&](const double* f, int i, int a, int b, int c) { return f[i + a + b * s1 + c * s2]; };
            const double ih0 = 1.0 / h(j), ih1 = 1.0 / h(j + 1);
            auto Dh = [&](double a, int b) { if constexpr (Recip) return a * (b ? ih1 : ih0); else return a / h(j + b); };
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
                return nuXY(i, b) * (Dh(at(pu, i, 0, b, 0) - at(pu, i, 0, b - 1, 0), b) +
                                     Dx(at(pv, i, 0, b, 0) - at(pv, i, -1, b, 0)));
            };
            auto tauXZ = [&](int i, int c) {   // x-face i, centre j, z-face k + c
                return nuXZ(i, c) * (Dz(at(pu, i, 0, 0, c) - at(pu, i, 0, 0, c - 1)) + Dx(at(pw, i, 0, 0, c) - at(pw, i, -1, 0, c)));
            };
            auto tauYZ = [&](int i, int b, int c) {   // centre i, y-face j + b, z-face k + c
                return nuYZ(i, b, c) * (Dz(at(pv, i, 0, b, c) - at(pv, i, 0, b, c - 1)) +
                                        Dh(at(pw, i, 0, b, c) - at(pw, i, 0, b - 1, c), b));
            };
            const double dyj = dy(j), dyjm = dy(j - 1), hj = h(j);
            const double idyj = 1.0 / dyj, idyjm = 1.0 / dyjm;
            auto Dy = [&](double a) { if constexpr (Recip) return a * idyj; else return a / dyj; };
            auto Dym = [&](double a) { if constexpr (Recip) return a * idyjm; else return a / dyjm; };
            auto Dhj = [&](double a) { if constexpr (Recip) return a * ih0; else return a / hj; };
            // ---------- u at (x-face i, centre j, centre k)
#pragma omp simd
            for (int i = 0; i < n0; ++i) {
                const double ua = 0.5 * (at(pu, i, 0, 0, 0) + at(pu, i, 1, 0, 0)), ub = 0.5 * (at(pu, i, -1, 0, 0) + at(pu, i, 0, 0, 0));
                const double cx = Dx(ua * ua - ub * ub);
                const double cy = Dy(0.5 * (at(pv, i, -1, 1, 0) + at(pv, i, 0, 1, 0)) * 0.5 * (at(pu, i, 0, 0, 0) + at(pu, i, 0, 1, 0)) -
                                     0.5 * (at(pv, i, -1, 0, 0) + at(pv, i, 0, 0, 0)) * 0.5 * (at(pu, i, 0, -1, 0) + at(pu, i, 0, 0, 0)));
                const double cz = Dz(0.5 * (at(pw, i, -1, 0, 1) + at(pw, i, 0, 0, 1)) * 0.5 * (at(pu, i, 0, 0, 0) + at(pu, i, 0, 0, 1)) -
                                     0.5 * (at(pw, i, -1, 0, 0) + at(pw, i, 0, 0, 0)) * 0.5 * (at(pu, i, 0, 0, -1) + at(pu, i, 0, 0, 0)));
                const double txxA = Dx(2 * at(pn, i, 0, 0, 0) * (at(pu, i, 1, 0, 0) - at(pu, i, 0, 0, 0)));
                const double txxB = Dx(2 * at(pn, i, -1, 0, 0) * (at(pu, i, 0, 0, 0) - at(pu, i, -1, 0, 0)));
                const double visc = Dx(txxA - txxB) + Dy(tauXY(i, 1, 0) - tauXY(i, 0, 0)) + Dz(tauXZ(i, 1) - tauXZ(i, 0));
                r0[i] = RT(-(cx + cy + cz) + visc + G);
            }
            // ---------- v at (centre i, y-face j, centre k); wall faces stay 0
            if (j >= j0v_) {
                const double qa = dyjm / (2 * hj), qb = dyj / (2 * hj);   // flux average
#pragma omp simd
                for (int i = 0; i < n0; ++i) {
                    const double cx = Dx((qa * at(pu, i, 1, -1, 0) + qb * at(pu, i, 1, 0, 0)) * 0.5 * (at(pv, i, 0, 0, 0) + at(pv, i, 1, 0, 0)) -
                                         (qa * at(pu, i, 0, -1, 0) + qb * at(pu, i, 0, 0, 0)) * 0.5 * (at(pv, i, -1, 0, 0) + at(pv, i, 0, 0, 0)));
                    const double va = 0.5 * (at(pv, i, 0, 0, 0) + at(pv, i, 0, 1, 0)), vb = 0.5 * (at(pv, i, 0, -1, 0) + at(pv, i, 0, 0, 0));
                    const double cy = Dhj(va * va - vb * vb);
                    const double cz = Dz((qa * at(pw, i, 0, -1, 1) + qb * at(pw, i, 0, 0, 1)) * 0.5 * (at(pv, i, 0, 0, 0) + at(pv, i, 0, 0, 1)) -
                                         (qa * at(pw, i, 0, -1, 0) + qb * at(pw, i, 0, 0, 0)) * 0.5 * (at(pv, i, 0, 0, -1) + at(pv, i, 0, 0, 0)));
                    const double tyyA = Dy(2 * at(pn, i, 0, 0, 0) * (at(pv, i, 0, 1, 0) - at(pv, i, 0, 0, 0)));
                    const double tyyB = Dym(2 * at(pn, i, 0, -1, 0) * (at(pv, i, 0, 0, 0) - at(pv, i, 0, -1, 0)));
                    const double visc = Dx(tauXY(i + 1, 0, 0) - tauXY(i, 0, 0)) + Dhj(tyyA - tyyB) + Dz(tauYZ(i, 0, 1) - tauYZ(i, 0, 0));
                    r1[i] = RT(-(cx + cy + cz) + visc);
                }
            } else {
                for (int i = 0; i < n0; ++i) r1[i] = RT(0);
            }
            // ---------- w at (centre i, centre j, z-face k)
#pragma omp simd
            for (int i = 0; i < n0; ++i) {
                const double cx = Dx(0.5 * (at(pu, i, 1, 0, -1) + at(pu, i, 1, 0, 0)) * 0.5 * (at(pw, i, 0, 0, 0) + at(pw, i, 1, 0, 0)) -
                                     0.5 * (at(pu, i, 0, 0, -1) + at(pu, i, 0, 0, 0)) * 0.5 * (at(pw, i, -1, 0, 0) + at(pw, i, 0, 0, 0)));
                const double cy = Dy(0.5 * (at(pv, i, 0, 1, -1) + at(pv, i, 0, 1, 0)) * 0.5 * (at(pw, i, 0, 0, 0) + at(pw, i, 0, 1, 0)) -
                                     0.5 * (at(pv, i, 0, 0, -1) + at(pv, i, 0, 0, 0)) * 0.5 * (at(pw, i, 0, -1, 0) + at(pw, i, 0, 0, 0)));
                const double wa = 0.5 * (at(pw, i, 0, 0, 0) + at(pw, i, 0, 0, 1)), wb = 0.5 * (at(pw, i, 0, 0, -1) + at(pw, i, 0, 0, 0));
                const double cz = Dz(wa * wa - wb * wb);
                const double tzzA = Dz(2 * at(pn, i, 0, 0, 0) * (at(pw, i, 0, 0, 1) - at(pw, i, 0, 0, 0)));
                const double tzzB = Dz(2 * at(pn, i, 0, 0, -1) * (at(pw, i, 0, 0, 0) - at(pw, i, 0, 0, -1)));
                const double visc = Dx(tauXZ(i + 1, 0) - tauXZ(i, 0)) + Dy(tauYZ(i, 1, 0) - tauYZ(i, 0, 0)) + Dz(tzzA - tzzB);
                r2[i] = RT(-(cx + cy + cz) + visc);
            }
        }
        out.planeDone(k);
    }
}

// A-051 (opt-in `momentum.fused_stage`): one sweep per RK stage. rhsT writes plane k's rows into fbuf_ (2 planes x 3 components,
// FP64); once plane k is complete, plane k-1 is updated: nothing reads its old values any more (the stencil reaches k +- 1 only, and
// the z ghosts are copies made before the stage). The update reads R_old and writes R_new into the same array, so there is no R_new
// array, no swap, and neither R_new's write-allocate nor its re-read; u, v, w of plane k-1 are still in cache from the stencil.
// The expressions are step()'s, term for term, so with FP64 tendencies the result is the unfused one. With FP32 tendencies
// (A-046) the current stage's R enters unrounded and only the stored R_old is rounded.
// A-057 item 1: two dead accesses of R_old are skipped. With zeta = 0 (stage 0) R_old is not read: zs * R_old adds a zero (the
// sum differs from main's only in the sign of an exact zero). In the last stage R is not stored: the next step's stage 0 does not
// read it, and it is not part of the checkpoint. Each combination is its own instantiation of the update's loops (branch-free),
// picked per plane at run time; rhsT is instantiated as on main.
void Channel::fusedStage(double gs, double zs, double a, double dt, bool last) {
    const int n0 = d_.n[0], n1 = d_.n[1], n2 = d_.n[2];
    const long s1 = U[0].s1;
    const size_t plane = size_t(n1) * size_t(s1);
    const bool rc = P_.projectionReciprocal;   // A-050: the pressure gradient by reciprocals; else main's loop
    Field &u = U[0], &v = U[1], &w = U[2];
    auto run = [&](auto& Ro) {
        using T = std::remove_reference_t<decltype(Ro[0].v[0])>;
        auto update = [&](int k, auto readOld, auto storeNew) {
            constexpr bool rd = decltype(readOld)::value, st = decltype(storeNew)::value;
            const double* b0 = fbuf_.data() + size_t(k & 1) * 3 * plane;
            for (int j = 0; j < n1; ++j) {
                const double* rn0 = b0 + size_t(j) * s1;
                const double* rn1 = rn0 + plane;
                const double* rn2 = rn1 + plane;
                // the tendency term of component c at i: main's gs * rn + zs * R_old, or gs * rn alone when zs = 0 (A-057)
                auto tend = [&](int c, const double* rn, int i) {
                    if constexpr (rd) return gs * rn[i] + zs * Ro[c](i, j, k);
                    else return gs * rn[i];
                };
                if (rc) {
                    const double gx = a * dt / dx_, gy = a * dt / h(j), gz = a * dt / dz_;
                    for (int i = 0; i < n0; ++i) {
                        u(i, j, k) += dt * tend(0, rn0, i) - gx * (p(i, j, k) - p(i - 1, j, k));
                        if (j >= j0v_)
                            v(i, j, k) += dt * tend(1, rn1, i) - gy * (p(i, j, k) - p(i, j - 1, k));
                        w(i, j, k) += dt * tend(2, rn2, i) - gz * (p(i, j, k) - p(i, j, k - 1));
                        if constexpr (st) {
                            Ro[0](i, j, k) = T(rn0[i]);
                            Ro[1](i, j, k) = T(rn1[i]);
                            Ro[2](i, j, k) = T(rn2[i]);
                        }
                    }
                } else
                for (int i = 0; i < n0; ++i) {
                    u(i, j, k) += dt * tend(0, rn0, i) -
                                  a * dt * (p(i, j, k) - p(i - 1, j, k)) / dx_;
                    if (j >= j0v_)
                        v(i, j, k) += dt * tend(1, rn1, i) -
                                      a * dt * (p(i, j, k) - p(i, j - 1, k)) / h(j);
                    w(i, j, k) += dt * tend(2, rn2, i) -
                                  a * dt * (p(i, j, k) - p(i, j, k - 1)) / dz_;
                    if constexpr (st) {
                        Ro[0](i, j, k) = T(rn0[i]);
                        Ro[1](i, j, k) = T(rn1[i]);
                        Ro[2](i, j, k) = T(rn2[i]);
                    }
                }
            }
        };
        using Y = std::true_type;
        using N = std::false_type;
        const bool readOld = zs != 0.0, storeNew = !last;
        // Chosen per plane at run time, so rhsT has one instantiation per Recip, as on main. (One sweep per combination made
        // four, and GCC then inlined rhsT's helpers differently: other FMAs, so not bitwise, even on the unfused path.)
        auto updatePlane = [&](int k) {
            if (readOld && storeNew) update(k, Y{}, Y{});
            else if (readOld) update(k, Y{}, N{});
            else if (storeNew) update(k, N{}, Y{});
            else update(k, N{}, N{});   // a one-stage scheme: neither
        };
        auto out = rowSink<double>(
            [&](int c, int j, int k) { return fbuf_.data() + (size_t(k & 1) * 3 + size_t(c)) * plane + size_t(j) * s1; },
            [&](int k) { if (k > 0) updatePlane(k - 1); });
        if (P_.momentumReciprocal) rhsT<true>(out);
        else rhsT<false>(out);
        updatePlane(n2 - 1);
    };
    if (P_.tendencyFp32) run(RoldF_);
    else run(Rold_);
}

}  // namespace chan
