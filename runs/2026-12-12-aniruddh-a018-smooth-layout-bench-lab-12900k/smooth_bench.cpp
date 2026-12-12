// A-018 step 1: one red-black y-line Gauss-Seidel colour pass (PoissonMG::smooth's arithmetic) in two storage layouts.
//   A (current): index (i+1) + sx*j + sp*(k+1), sx = nx+2, sp = sx*Ny: a colour pass loops k, j, then i over one x row (nx/2 cells).
//   B (y slowest): index (i+1) + sx*(k+1) + sxz*j, sx odd (nx+2 or nx+3), sxz = sx*(nz+2): with sx odd, one colour is every second
//     element of the flat x-z plane, so a pass loops j, then one long stride-2 loop over the interior rows (x ghost columns included and
//     reset afterwards, as the real code refreshes ghosts before every pass).
// Both start from the same data with the same frozen ghost values; the interiors must agree (FP64: to round-off, same expression).
// Usage: smooth_bench nx Ny nz reps        prints ns per interior cell per colour pass for FP64 / FP32, layout A / B, and the difference.
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <vector>

static double val(int i, int j, int k, int s) {   // deterministic data, ghosts included
    unsigned h = unsigned(i + 7) * 73856093u ^ unsigned(j + 11) * 19349663u ^ unsigned(k + 13) * 83492791u ^ unsigned(s) * 2654435761u;
    h ^= h >> 13; h *= 0x5bd1e995u; h ^= h >> 15;
    return double(h % 100000u) / 100000.0 - 0.5;
}

template <class T>
struct Run {
    int nx, Ny, nz;
    long sx, sp, sxz;
    bool yslow;
    std::vector<T> P, R, P0;
    std::vector<T> a, inv, cp;
    T cx, cz;
    long at(int i, int j, int k) const { return yslow ? (i + 1) + sx * (k + 1) + sxz * j : (i + 1) + sx * j + sp * (k + 1); }
    Run(int nx_, int Ny_, int nz_, bool ys) : nx(nx_), Ny(Ny_), nz(nz_), yslow(ys) {
        if (ys) {
            sx = (nx + 2) % 2 ? nx + 2 : nx + 3;
            sxz = sx * (nz + 2);
            P.assign(size_t(sxz) * Ny, T(0));
        } else {
            sx = nx + 2;
            sp = sx * Ny;
            P.assign(size_t(sp) * (nz + 2), T(0));
        }
        R = P;
        for (int k = -1; k <= nz; ++k)
            for (int j = 0; j < Ny; ++j)
                for (int i = -1; i <= nx; ++i) {
                    P[size_t(at(i, j, k))] = T(val(i, j, k, 1));
                    R[size_t(at(i, j, k))] = T(val(i, j, k, 2));
                }
        P0 = P;
        // a graded y operator like the channel's: a_j, c_j > 0, b_j = -(a_j + c_j) with Neumann ends; shift by -2(cx + cz)
        const double dx = 0.2, dz = 0.07;
        cx = T(1.0 / (dx * dx));
        cz = T(1.0 / (dz * dz));
        std::vector<double> ad(Ny), bd(Ny), cd(Ny);
        for (int j = 0; j < Ny; ++j) {
            const double h = 0.01 + 0.04 * std::sin(M_PI * (j + 0.5) / Ny);
            ad[size_t(j)] = j > 0 ? 1.0 / (h * h) : 0.0;
            cd[size_t(j)] = j < Ny - 1 ? 1.0 / (h * h) : 0.0;
            bd[size_t(j)] = -(ad[size_t(j)] + cd[size_t(j)]);
        }
        a.resize(size_t(Ny));
        inv.resize(size_t(Ny));
        cp.resize(size_t(Ny));
        double cpPrev = 0;
        const double shift = -2.0 * (double(cx) + double(cz));
        for (int j = 0; j < Ny; ++j) {
            const double m = bd[size_t(j)] + shift - (j > 0 ? ad[size_t(j)] * cpPrev : 0.0);
            inv[size_t(j)] = T(1.0 / m);
            cp[size_t(j)] = T(cd[size_t(j)] / m);
            a[size_t(j)] = T(ad[size_t(j)]);
            cpPrev = cd[size_t(j)] / m;
        }
    }
    void resetGhosts() {   // the frozen ghost values (x columns and z planes)
        for (int k = -1; k <= nz; ++k)
            for (int j = 0; j < Ny; ++j) {
                P[size_t(at(-1, j, k))] = P0[size_t(at(-1, j, k))];
                P[size_t(at(nx, j, k))] = P0[size_t(at(nx, j, k))];
                if (k == -1 || k == nz)
                    for (int i = 0; i < nx; ++i) P[size_t(at(i, j, k))] = P0[size_t(at(i, j, k))];
            }
    }
    void passA(int colour) {   // = PoissonMG::smooth (ioff = koff = 0)
        for (int k = 0; k < nz; ++k) {
            const int i0 = (colour + k) & 1;
            T* Pk = P.data() + at(0, 0, k);
            const T* Rk = R.data() + at(0, 0, k);
            for (int i = i0; i < nx; i += 2)
                Pk[i] = (Rk[i] - cx * (Pk[i - 1] + Pk[i + 1]) - cz * (Pk[i - sp] + Pk[i + sp])) * inv[0];
            for (int j = 1; j < Ny; ++j) {
                T* Pj = Pk + sx * j;
                const T* Rj = Rk + sx * j;
                const T aj = a[size_t(j)], ij = inv[size_t(j)];
                for (int i = i0; i < nx; i += 2)
                    Pj[i] = (Rj[i] - cx * (Pj[i - 1] + Pj[i + 1]) - cz * (Pj[i - sp] + Pj[i + sp]) - aj * Pj[i - sx]) * ij;
            }
            for (int j = Ny - 2; j >= 0; --j) {
                T* Pj = Pk + sx * j;
                const T cj = cp[size_t(j)];
                for (int i = i0; i < nx; i += 2) Pj[i] -= cj * Pj[i + sx];
            }
        }
        resetGhosts();   // as B (the real code refreshes ghosts before every pass in either layout)
    }
    void passB(int colour) {   // y slowest: flat stride-2 loop over the interior rows of each x-z plane
        const long q0 = sx * 1, q1 = sx * (nz + 1);   // rows k = 0 .. nz-1 (x ghost columns included)
        const long start = q0 + ((q0 + colour) & 1);   // (i, k) sits at q = (i+1) + sx (k+1) == i + k (mod 2) for sx odd: colour c <=> q == c (mod 2)
        {
            T* P0j = P.data();
            const T* R0 = R.data();
            for (long q = start; q < q1; q += 2)
                P0j[q] = (R0[q] - cx * (P0j[q - 1] + P0j[q + 1]) - cz * (P0j[q - sx] + P0j[q + sx])) * inv[0];
        }
        for (int j = 1; j < Ny; ++j) {
            T* Pj = P.data() + sxz * j;
            const T* Rj = R.data() + sxz * j;
            const T aj = a[size_t(j)], ij = inv[size_t(j)];
            for (long q = start; q < q1; q += 2)
                Pj[q] = (Rj[q] - cx * (Pj[q - 1] + Pj[q + 1]) - cz * (Pj[q - sx] + Pj[q + sx]) - aj * Pj[q - sxz]) * ij;
        }
        for (int j = Ny - 2; j >= 0; --j) {
            T* Pj = P.data() + sxz * j;
            const T cj = cp[size_t(j)];
            for (long q = start; q < q1; q += 2) Pj[q] -= cj * Pj[q + sxz];
        }
        resetGhosts();
    }
    void pass(int colour) { yslow ? passB(colour) : passA(colour); }
};

template <class T>
static void bench(int nx, int Ny, int nz, int reps) {
    Run<T> A(nx, Ny, nz, false), B(nx, Ny, nz, true);
    for (int s = 0; s < 4; ++s) { A.pass(s & 1); B.pass(s & 1); }   // check: 2 sweeps from the same data
    double d = 0, m = 0;
    for (int k = 0; k < nz; ++k)
        for (int j = 0; j < Ny; ++j)
            for (int i = 0; i < nx; ++i) {
                d = std::max(d, std::fabs(double(A.P[size_t(A.at(i, j, k))]) - double(B.P[size_t(B.at(i, j, k))])));
                m = std::max(m, std::fabs(double(A.P[size_t(A.at(i, j, k))])));
            }
    double tA = 1e30, tB = 1e30;
    for (int trial = 0; trial < 5; ++trial) {   // best of 5 blocks of reps passes
        auto t0 = std::chrono::steady_clock::now();
        for (int r = 0; r < reps; ++r) A.pass(r & 1);
        auto t1 = std::chrono::steady_clock::now();
        for (int r = 0; r < reps; ++r) B.pass(r & 1);
        auto t2 = std::chrono::steady_clock::now();
        tA = std::min(tA, std::chrono::duration<double>(t1 - t0).count());
        tB = std::min(tB, std::chrono::duration<double>(t2 - t1).count());
    }
    const double cells = double(nx) * Ny * nz;
    std::printf("%-6s %4dx%3dx%4d  A (x rows) %7.3f ns/cell  B (y slowest) %7.3f ns/cell  A/B %5.2f  max|A-B| %.1e rel  (sum %.3g)\n",
                sizeof(T) == 8 ? "FP64" : "FP32", nx, Ny, nz, 1e9 * tA / (reps * cells), 1e9 * tB / (reps * cells), tA / tB, d / m,
                double(A.P[size_t(A.at(1, 1, 1))]) + double(B.P[size_t(B.at(1, 1, 1))]));
}

int main(int argc, char** argv) {
    if (argc < 5) { std::fprintf(stderr, "usage: smooth_bench nx Ny nz reps\n"); return 2; }
    const int nx = std::atoi(argv[1]), Ny = std::atoi(argv[2]), nz = std::atoi(argv[3]), reps = std::atoi(argv[4]);
    bench<double>(nx, Ny, nz, reps);
    bench<float>(nx, Ny, nz, reps);
    return 0;
}
