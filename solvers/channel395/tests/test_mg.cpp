// A-012: the multigrid pressure solver (core/poisson_mg.hpp) against the direct FFT solver on the same operator.
//
//   mpirun -n 3 ./build/test_mg case/grid.dat 1,1,3 [bench]    (rank grid 1 x 1 x pz; Nz % pz == 0)
// bench: also times cold solves to 1e-3 and 1e-6 for several cycle types (information only).
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <string>
#include <vector>
#include "../src/case/grid.hpp"
#include "../src/case/pressure.hpp"
#include "../src/core/comm.hpp"
#include "../src/core/poisson_fft.hpp"
#include "../src/core/poisson_mg.hpp"

using namespace core;

static int nfail = 0;
static void report(const Decomp& d, const char* name, bool ok, const char* detail = "") {
    ok = gSum(ok ? 0.0 : 1.0, d) == 0.0;
    if (d.rank == 0) std::printf("%s %s%s\n", ok ? "PASS" : "FAIL", name, detail);
    if (!ok) ++nfail;
}

static double noise(int gi, int gj, int gk) {   // deterministic, the same on any rank count
    uint64_t h = uint64_t(gi) * 0x9E3779B97F4A7C15ull ^ uint64_t(gj) * 0xC2B2AE3D27D4EB4Full ^
                 uint64_t(gk) * 0x165667B19E3779F9ull;
    h ^= h >> 33; h *= 0xFF51AFD7ED558CCDull; h ^= h >> 33;
    return double(h >> 11) / double(1ull << 53) * 2.0 - 1.0;
}

static double maxAbsDiff(const Field& x, const Field& y, const Decomp& d) {
    double e = 0;
    for (int k = 0; k < d.n[2]; ++k)
        for (int j = 0; j < d.n[1]; ++j)
            for (int i = 0; i < d.n[0]; ++i) e = std::max(e, std::fabs(x(i, j, k) - y(i, j, k)));
    return gMax(e, d);
}

static int run(int argc, char** argv) {
    if (argc < 3) {
        std::fprintf(stderr, "usage: test_mg grid.dat 1,1,pz\n");
        MPI_Abort(MPI_COMM_WORLD, 2);
    }
    std::array<int, 3> dreq{1, 1, 0};
    std::sscanf(argv[2], "%d,%d,%d", &dreq[0], &dreq[1], &dreq[2]);
    chan::Grid g = chan::readGrid(argv[1], MPI_COMM_WORLD);
    Decomp d = makeDecomp(MPI_COMM_WORLD, chan::sizes(g), {true, false, true}, dreq);
    std::vector<double> a, b, c;
    chan::pressureCoeffsY(g.ax[1], a, b, c);
    const double dx = chan::uniformSpacing(g.ax[0], d), dz = chan::uniformSpacing(g.ax[2], d);
    PoissonFFT fft(d, dx, dz, a, b, c);
    MgOptions o;
    o.tol = 1e-11;
    o.maxCycles = 80;
    o.warm = true;
    PoissonMG mg(d, dx, dz, a, b, c, o);
    if (d.rank == 0)
        std::printf("ranks %d, process grid %d x %d x %d, mesh %dx%dx%d, levels %s\n", d.size, d.dims[0], d.dims[1],
                    d.dims[2], d.gn[0], d.gn[1], d.gn[2], mg.describe().c_str());

    // r = L(random field): compatible by construction, like the divergence of a velocity field.
    Field pt(d.n), r(d.n), pf(d.n), pm(d.n), Lp(d.n);
    pt.setInterior([&](int i, int j, int k) { return noise(d.off[0] + i, d.off[1] + j, d.off[2] + k); });
    exchange({&pt}, d);
    chan::applyPressureLaplacian(pt, r, g, d);
    fft.solve(r, pf);
    double scale = 0;
    for (double v : pf.v) scale = std::max(scale, std::fabs(v));
    scale = gMax(scale, d);

    // 1. Converged multigrid = the direct solution (same constant: x-z mean of the last y row is 0).
    long r0 = stats.allreduces, h0 = stats.haloCalls, a0 = stats.alltoalls;
    mg.solve(r, pm);
    const long cyc = mg.cycles(), red = stats.allreduces - r0, halos = stats.haloCalls - h0, a2a = stats.alltoalls - a0;
    const double rho = std::pow(mg.lastResidual(), 1.0 / double(cyc));   // mean residual reduction per V-cycle
    char buf[200];
    const double err = maxAbsDiff(pm, pf, d) / scale;
    std::snprintf(buf, sizeof buf, " (%ld cycles to %.1e, max |phi_mg - phi_fft| %.2e relative)", cyc, mg.lastResidual(), err);
    report(d, "multigrid converges to the direct solution", mg.capped() == 0 && err < 1e-6, buf);
    exchange({&pm}, d);
    chan::applyPressureLaplacian(pm, Lp, g, d);
    double res = 0, rmax = 0;
    for (int k = 0; k < d.n[2]; ++k)
        for (int j = 0; j < d.n[1]; ++j)
            for (int i = 0; i < d.n[0]; ++i) {
                res = std::max(res, std::fabs(Lp(i, j, k) - r(i, j, k)));
                rmax = std::max(rmax, std::fabs(r(i, j, k)));
            }
    res = gMax(res, d) / gMax(rmax, d);
    std::snprintf(buf, sizeof buf, " (max residual %.2e relative)", res);
    report(d, "multigrid solution satisfies L phi = r", res < 1e-9, buf);
    std::snprintf(buf, sizeof buf, " (%.3f per cycle)", rho);
    report(d, "V(2,1) convergence factor below 0.6", rho < 0.6, buf);   // 0.1-0.15 when z coarsens by 2/3; 0.53 with z blocks of 5
    std::snprintf(buf, sizeof buf, " (%ld all-to-alls, %ld reductions = cycles + 0 extra, %ld halo exchanges)", a2a, red,
                  halos);
    const long gathers = d.dims[2] > 1 ? cyc : 0;   // the coarsest level's all-gather is counted with the reductions
    report(d, "communication: no all-to-alls, one reduction per cycle", a2a == 0 && red == cyc + gathers, buf);

    // 2. Warm start: the same rhs again needs one cycle.
    {
        const long c0 = mg.cycles();
        mg.solve(r, pm);
        std::snprintf(buf, sizeof buf, " (%ld)", mg.cycles() - c0);
        report(d, "warm start from the previous solution: 1 cycle", mg.cycles() - c0 == 1, buf);
    }

    // 3. Fixed cycle count (tol 0): exactly that many cycles, one reduction per solve (the constant), cold start.
    {
        MgOptions f;
        f.tol = 0;
        f.maxCycles = 4;
        f.warm = false;
        PoissonMG mf(d, dx, dz, a, b, c, f);
        Field p4(d.n);
        const long rr0 = stats.allreduces;
        mf.solve(r, p4);
        mf.solve(r, p4);
        const long nred = stats.allreduces - rr0 - (d.dims[2] > 1 ? 8 : 0);
        const double e4 = maxAbsDiff(p4, pf, d) / scale;
        std::snprintf(buf, sizeof buf, " (cycles %ld, reductions %ld, max error %.2e relative ~ %.3f^4)", mf.cycles(), nred, e4,
                      std::pow(e4, 0.25));
        report(d, "fixed 4 cycles: 2 solves x 4 cycles, 1 reduction per solve, error < 0.7^4", mf.cycles() == 8 && nred == 2 &&
               e4 < std::pow(0.7, 4), buf);
    }

    // 4. Time per solve (slowest rank): multigrid to 1e-6 (warm, as in a run) vs the direct solver. Information only.
    {
        MgOptions t;
        t.tol = 1e-6;
        t.warm = true;
        PoissonMG mt(d, dx, dz, a, b, c, t);
        Field q(d.n);
        const int reps = 20;
        auto timeIt = [&](auto&& f) {
            MPI_Barrier(d.comm);
            auto t0 = std::chrono::steady_clock::now();
            for (int n = 0; n < reps; ++n) f();
            return gMax(std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count() / reps, d);
        };
        const double tf = timeIt([&] { fft.solve(r, q); });
        const double tm = timeIt([&] { mt.solve(r, q); });   // the first solve is cold, the others warm (same rhs: 1 cycle)
        Field z(d.n);
        MgOptions t2 = t;
        t2.warm = false;
        PoissonMG mc(d, dx, dz, a, b, c, t2);
        const double tc = timeIt([&] { mc.solve(r, z); });
        if (d.rank == 0)
            std::printf("time per solve: FFT %.3f ms; multigrid to 1e-6 cold %.3f ms (%.1f cycles, F = %.2f), "
                        "warm same rhs %.3f ms\n",
                        1e3 * tf, 1e3 * tc, double(mc.cycles()) / reps, tc / tf, 1e3 * tm);
    }

    // 5. bench: cold solves (zero start) to 1e-3 and 1e-6 for several cycle types; F = time / FFT time.
    if (argc > 3 && std::string(argv[3]) == "bench") {
        struct Cfg { const char* name; int pre, post, gamma; double aniso; int maxFactor; };
        const Cfg cfgs[] = {{"V(1,1) f3", 1, 1, 1, 2.0, 3}, {"V(2,1) f3", 2, 1, 1, 2.0, 3}, {"V(2,2) f3", 2, 2, 1, 2.0, 3},
                            {"V(3,1) f3", 3, 1, 1, 2.0, 3}, {"V(1,1) f7", 1, 1, 1, 2.0, 7}, {"V(2,1) f7", 2, 1, 1, 2.0, 7}};
        Field q(d.n);
        const int reps = 10;
        MPI_Barrier(d.comm);
        auto t0 = std::chrono::steady_clock::now();
        for (int n = 0; n < reps; ++n) fft.solve(r, q);
        const double tf = gMax(std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count() / reps, d);
        if (d.rank == 0) std::printf("bench: FFT %.3f ms per solve\n", 1e3 * tf);
        for (const Cfg& k : cfgs)
            for (double tol : {1e-3, 1e-6}) {
                MgOptions b0;
                b0.pre = k.pre;
                b0.post = k.post;
                b0.gamma = k.gamma;
                b0.aniso = k.aniso;
                b0.maxFactor = k.maxFactor;
                b0.tol = tol;
                b0.maxCycles = 200;
                b0.warm = false;
                PoissonMG m(d, dx, dz, a, b, c, b0);
                MPI_Barrier(d.comm);
                t0 = std::chrono::steady_clock::now();
                for (int n = 0; n < reps; ++n) m.solve(r, q);
                const double tm = gMax(std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count() / reps, d);
                const double cpb = double(m.cycles()) / reps;
                if (d.rank == 0)
                    std::printf("bench: %-12s tol %.0e  %5.1f cycles  %.3f per cycle  %8.3f ms  F = %5.2f  (%.3f ms per cycle)  %s\n",
                                k.name, tol, cpb, std::pow(m.lastResidual(), 1.0 / cpb), 1e3 * tm, tm / tf, 1e3 * tm / cpb,
                                m.describe().c_str());
            }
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
