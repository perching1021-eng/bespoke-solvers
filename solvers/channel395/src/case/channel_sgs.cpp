// Channel::updateNutRows (A-034): the WALE eddy viscosity of Channel::updateNut, one (j, k) row at a time through raw row pointers,
// with the i loop under `omp simd`. In its own translation unit so the build can give it -fno-math-errno (GCC and Clang, see
// CMakeLists.txt): with errno semantics std::sqrt keeps a call path for negative arguments and the loop stays scalar; without them it is
// one vector square root. The flag changes no result (sqrt is correctly rounded either way; only errno is not set).
//
// The expressions are updateNut's, term for term and in the same order: the accessors below take the same absolute (i, j, k) indices.
// The results are NOT bitwise those of updateNut under GCC's default -ffp-contract=fast: the vector loop contracts different
// multiply-adds into FMAs than the scalar loop (with -ffp-contract=off the two are identical, lab-2 job 345). The difference is
// rounding (~4e-16 after 12 steps); tests/restart_test.sh checks it to 1e-12, and the accuracy gate passed on it (A-035,
// run record a035-wale-simd-acc-60x76x90-lab-12900k-2).
#include <cmath>
#include "channel.hpp"

namespace chan {

using core::Field;

void Channel::updateNutRows() {
    const Field &u = U[0], &v = U[1], &w = U[2];
    const double dx = dx_, dz = dz_, Ck = P_.Ck, Cw = P_.Cw, nuMol = P_.nu;
    const int n0 = d_.n[0], n1 = d_.n[1], n2 = d_.n[2];
    const long s1 = u.s1, s2 = u.s2;   // every field here has the same shape and ghosts
    for (int k = 0; k < n2; ++k)
        for (int j = 0; j < n1; ++j) {
            const double D = std::cbrt(dx * dy(j) * dz);
            const double cK = (Cw * Cw * D / Ck) * (Cw * Cw * D / Ck);
            const double dyj = dy(j), wloJ = wlo(j), whiJ = whi(j), wloJ1 = wlo(j + 1), whiJ1 = whi(j + 1);
            const long o = u.idx(0, j, k);
            const double* __restrict pu = u.v.data() + o;
            const double* __restrict pv = v.v.data() + o;
            const double* __restrict pw = w.v.data() + o;
            double* __restrict pn = nu.v.data() + o;
            // f(ii, jj, kk) for a cell of this row's neighbourhood, by absolute index as in updateNut
            auto at = [&](const double* f, int ii, int jj, int kk) { return f[ii + (jj - j) * s1 + (kk - k) * s2]; };
            auto uc = [&](int ii, int jj, int kk) { return 0.5 * (at(pu, ii, jj, kk) + at(pu, ii + 1, jj, kk)); };
            auto vc = [&](int ii, int jj, int kk) { return 0.5 * (at(pv, ii, jj, kk) + at(pv, ii, jj + 1, kk)); };
            auto wc = [&](int ii, int jj, int kk) { return 0.5 * (at(pw, ii, jj, kk) + at(pw, ii, jj, kk + 1)); };
#pragma omp simd
            for (int i = 0; i < n0; ++i) {
                double g[3][3];
                g[0][0] = (at(pu, i + 1, j, k) - at(pu, i, j, k)) / dx;
                g[1][1] = (at(pv, i, j + 1, k) - at(pv, i, j, k)) / dyj;
                g[2][2] = (at(pw, i, j, k + 1) - at(pw, i, j, k)) / dz;
                g[1][0] = ((wloJ1 * uc(i, j, k) + whiJ1 * uc(i, j + 1, k)) -
                           (wloJ * uc(i, j - 1, k) + whiJ * uc(i, j, k))) / dyj;
                g[2][0] = (uc(i, j, k + 1) - uc(i, j, k - 1)) / (2 * dz);
                g[0][1] = (vc(i + 1, j, k) - vc(i - 1, j, k)) / (2 * dx);
                g[2][1] = (vc(i, j, k + 1) - vc(i, j, k - 1)) / (2 * dz);
                g[0][2] = (wc(i + 1, j, k) - wc(i - 1, j, k)) / (2 * dx);
                g[1][2] = ((wloJ1 * wc(i, j, k) + whiJ1 * wc(i, j + 1, k)) -
                           (wloJ * wc(i, j - 1, k) + whiJ * wc(i, j, k))) / dyj;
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
                const double kSgs = cK * Sd2 * Sd2 * Sd2 / (den * den + 1e-15);   // OpenFOAM's WALE small, on purpose (A-063 C2; see updateNut)
                pn[i] = nuMol + Ck * D * std::sqrt(kSgs);
            }
        }
}

}  // namespace chan
