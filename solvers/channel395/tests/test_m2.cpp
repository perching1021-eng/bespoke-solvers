// Milestone 2 tests: pencil transposes and the direct FFT pressure solver.
//
//   mpirun -n 4 ./build/test_m2 case/grid.dat 1,2,2     (rank grid 1 x py x pz)
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <vector>
#include "../src/case/grid.hpp"
#include "../src/case/pressure.hpp"
#include "../src/core/comm.hpp"
#include "../src/core/poisson_fft.hpp"

using namespace core;

static int nfail = 0;
static void report(const Decomp& d, const char* name, bool ok, const char* detail = "") {
    ok = gSum(ok ? 0.0 : 1.0, d) == 0.0;
    if (d.rank == 0) std::printf("%s %s%s\n", ok ? "PASS" : "FAIL", name, detail);
    if (!ok) ++nfail;
}

static double tag(int gi, int gj, int gk) { return gi + 100.0 * gj + 10000.0 * gk; }

// Deterministic pseudo-random value in [-1, 1] for a global cell (same on any rank count).
static double noise(int gi, int gj, int gk) {
    uint64_t h = uint64_t(gi) * 0x9E3779B97F4A7C15ull ^ uint64_t(gj) * 0xC2B2AE3D27D4EB4Full ^
                 uint64_t(gk) * 0x165667B19E3779F9ull;
    h ^= h >> 33; h *= 0xFF51AFD7ED558CCDull; h ^= h >> 33;
    return double(h >> 11) / double(1ull << 53) * 2.0 - 1.0;
}

// The whole test lives in run(), so every object holding MPI resources (the
// solver's sub-communicators) is destroyed before MPI_Finalize.
static int run(int argc, char** argv) {
    if (argc < 3) {
        std::fprintf(stderr, "usage: test_m2 grid.dat 1,py,pz\n");
        MPI_Abort(MPI_COMM_WORLD, 2);
    }
    std::array<int, 3> dreq{1, 0, 0};
    std::sscanf(argv[2], "%d,%d,%d", &dreq[0], &dreq[1], &dreq[2]);
    Decomp d = makeDecomp(MPI_COMM_WORLD, {40, 50, 30}, {true, false, true}, dreq);
    if (d.rank == 0)
        std::printf("ranks %d, process grid %d x %d x %d\n", d.size, d.dims[0], d.dims[1], d.dims[2]);

    chan::Grid g = chan::readGrid(argv[1], d);
    std::vector<double> a, b, c;
    chan::pressureCoeffsY(g.ax[1], a, b, c);
    PoissonFFT solver(d, chan::uniformSpacing(g.ax[0], d), chan::uniformSpacing(g.ax[2], d), a, b, c);

    // 1. Transposes: X -> Z -> Y put every value where its global index says,
    //    and the way back restores the original exactly.
    {
        const Box &BX = solver.boxX(), &BZ = solver.boxZ(), &BY = solver.boxY();
        auto fillTag = [](const Box& B, std::vector<double>& v) {
            v.resize(B.size());
            for (int k = 0; k < B.n[2]; ++k)
                for (int j = 0; j < B.n[1]; ++j)
                    for (int i = 0; i < B.n[0]; ++i)
                        v[i + long(B.n[0]) * (j + long(B.n[1]) * k)] = tag(B.lo[0] + i, B.lo[1] + j, B.lo[2] + k);
        };
        std::vector<double> x, z(BZ.size(), -1), y(BY.size(), -1), z2(BZ.size(), -1), x2(BX.size(), -1),
            ez, ey;
        fillTag(BX, x);
        fillTag(BZ, ez);
        fillTag(BY, ey);
        solver.xToZ(x.data(), z.data());
        solver.zToY(z.data(), y.data());
        solver.yToZ(y.data(), z2.data());
        solver.zToX(z2.data(), x2.data());
        report(d, "transpose X -> Z puts every value in place", z == ez);
        report(d, "transpose Z -> Y puts every value in place", y == ey);
        report(d, "transposes back Y -> Z -> X restore the field exactly", z2 == ez && x2 == x);
    }

    // 2. Direct solve: make r = L(phi_true) with the stencil, solve, compare.
    Field pt(d.n), r(d.n), phi(d.n), Lphi(d.n);
    pt.setInterior([&](int i, int j, int k) { return noise(d.off[0] + i, d.off[1] + j, d.off[2] + k); });
    exchange({&pt}, d);
    chan::applyPressureLaplacian(pt, r, g, d);
    solver.solve(r, phi);

    // phi may differ from phi_true by a constant: remove the mean difference.
    double sumDiff = 0, vol = 0, maxTrue = 0;
    for (int k = 0; k < d.n[2]; ++k)
        for (int j = 0; j < d.n[1]; ++j)
            for (int i = 0; i < d.n[0]; ++i) {
                double V = g.V(d.off[0] + i, d.off[1] + j, d.off[2] + k);
                sumDiff += (phi(i, j, k) - pt(i, j, k)) * V;
                vol += V;
                maxTrue = std::max(maxTrue, std::fabs(pt(i, j, k)));
            }
    const double shift = gSum(sumDiff, d) / gSum(vol, d);
    double err = 0;
    for (int k = 0; k < d.n[2]; ++k)
        for (int j = 0; j < d.n[1]; ++j)
            for (int i = 0; i < d.n[0]; ++i)
                err = std::max(err, std::fabs(phi(i, j, k) - shift - pt(i, j, k)));
    err = gMax(err, d) / gMax(maxTrue, d);

    exchange({&phi}, d);
    chan::applyPressureLaplacian(phi, Lphi, g, d);
    double res = 0, rmax = 0;
    for (int k = 0; k < d.n[2]; ++k)
        for (int j = 0; j < d.n[1]; ++j)
            for (int i = 0; i < d.n[0]; ++i) {
                res = std::max(res, std::fabs(Lphi(i, j, k) - r(i, j, k)));
                rmax = std::max(rmax, std::fabs(r(i, j, k)));
            }
    res = gMax(res, d) / gMax(rmax, d);
    char buf[128];
    std::snprintf(buf, sizeof buf, " (max error %.2e relative)", err);
    report(d, "solver recovers a random field", err < 1e-9, buf);
    std::snprintf(buf, sizeof buf, " (max residual %.2e relative)", res);
    report(d, "solution satisfies L phi = r", res < 1e-10, buf);

    // 3. Time per solve (slowest rank), and communication per solve.
    {
        const long a0 = stats.alltoalls, r0 = stats.allreduces;
        const int reps = 50;
        MPI_Barrier(d.comm);
        auto t0 = std::chrono::steady_clock::now();
        for (int n = 0; n < reps; ++n) solver.solve(r, phi);
        double t = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count() / reps;
        const long a1 = stats.alltoalls, r1 = stats.allreduces;
        t = gMax(t, d);
        if (d.rank == 0)
            std::printf("time per solve: %.3f ms (60000 cells); per solve: %ld all-to-alls, %ld global reductions\n",
                        1e3 * t, (a1 - a0) / reps, (r1 - r0) / reps);
    }

    if (d.rank == 0) std::printf("%s\n", nfail ? "FAILED" : "ALL PASS");
    return nfail ? 1 : 0;
}

int main(int argc, char** argv) {
    MPI_Init(&argc, &argv);
    int rc = run(argc, argv);
    MPI_Finalize();
    return rc;
}
