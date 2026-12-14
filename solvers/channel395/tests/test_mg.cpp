// A-012: the multigrid pressure solver (core/poisson_mg.hpp) against the direct FFT solver on the same operator.
//
//   mpirun -n 6 ./build/test_mg case/grid.dat 2,1,3 [bench]    (rank grid px x 1 x pz; Nx % px == 0, Nz % pz == 0; A-013)
// The FFT reference runs on its own x-pencil grid when px > 1; the two solutions are compared by global index.
// bench: also times cold solves to 1e-3 and 1e-6 for several cycle types, FP64 and mixed precision (information only).
#include <algorithm>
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

// The interior of f (decomposition d) as the global array, on every rank (test sizes only).
static std::vector<double> toGlobal(const Field& f, const Decomp& d) {
    std::vector<double> g(size_t(d.gn[0]) * d.gn[1] * d.gn[2], 0.0);
    for (int k = 0; k < d.n[2]; ++k)
        for (int j = 0; j < d.n[1]; ++j)
            for (int i = 0; i < d.n[0]; ++i)
                g[size_t(d.off[0] + i + long(d.gn[0]) * (d.off[1] + j + long(d.gn[1]) * (d.off[2] + k)))] = f(i, j, k);
    MPI_Allreduce(MPI_IN_PLACE, g.data(), int(g.size()), MPI_DOUBLE, MPI_SUM, d.comm);
    return g;
}

// max |x - g| over the interior of x (decomposition d), g global.
static double maxAbsDiff(const Field& x, const Decomp& d, const std::vector<double>& g) {
    double e = 0;
    for (int k = 0; k < d.n[2]; ++k)
        for (int j = 0; j < d.n[1]; ++j)
            for (int i = 0; i < d.n[0]; ++i)
                e = std::max(e, std::fabs(x(i, j, k) -
                                          g[size_t(d.off[0] + i + long(d.gn[0]) * (d.off[1] + j + long(d.gn[1]) * (d.off[2] + k)))]));
    return gMax(e, d);
}

static int run(int argc, char** argv) {
    if (argc < 3) {
        std::fprintf(stderr, "usage: test_mg grid.dat px,1,pz [bench]\n");
        MPI_Abort(MPI_COMM_WORLD, 2);
    }
    std::array<int, 3> dreq{1, 1, 0};
    std::sscanf(argv[2], "%d,%d,%d", &dreq[0], &dreq[1], &dreq[2]);
    chan::Grid g = chan::readGrid(argv[1], MPI_COMM_WORLD);
    Decomp d = makeDecomp(MPI_COMM_WORLD, chan::sizes(g), {true, false, true}, dreq);
    std::vector<double> a, b, c;
    chan::pressureCoeffsY(g.ax[1], a, b, c);
    const double dx = chan::uniformSpacing(g.ax[0], d), dz = chan::uniformSpacing(g.ax[2], d);
    // The direct solver needs whole x lines: with px > 1 it runs on its own x-pencil grid (dF).
    const Decomp dF = d.dims[0] == 1 ? d : makeDecomp(MPI_COMM_WORLD, chan::sizes(g), {true, false, true}, {1, 0, 0});
    PoissonFFT fft(dF, dx, dz, a, b, c);
    MgOptions o;
    o.tol = 1e-11;
    o.maxCycles = 80;
    o.warm = true;
    PoissonMG mg(d, dx, dz, a, b, c, o);
    if (d.rank == 0)
        std::printf("ranks %d, process grid %d x %d x %d, mesh %dx%dx%d, levels %s\n", d.size, d.dims[0], d.dims[1],
                    d.dims[2], d.gn[0], d.gn[1], d.gn[2], mg.describe().c_str());

    // r = L(random field): compatible by construction, like the divergence of a velocity field.
    Field pt(d.n), r(d.n), pm(d.n), Lp(d.n), ptF(dF.n), rF(dF.n), pf(dF.n);
    pt.setInterior([&](int i, int j, int k) { return noise(d.off[0] + i, d.off[1] + j, d.off[2] + k); });
    exchange({&pt}, d);
    chan::applyPressureLaplacian(pt, r, g, d);
    ptF.setInterior([&](int i, int j, int k) { return noise(dF.off[0] + i, dF.off[1] + j, dF.off[2] + k); });
    exchange({&ptF}, dF);
    chan::applyPressureLaplacian(ptF, rF, g, dF);
    fft.solve(rF, pf);
    const std::vector<double> gpf = toGlobal(pf, dF);
    double scale = 0;
    for (double v : gpf) scale = std::max(scale, std::fabs(v));

    // 1. Converged multigrid = the direct solution (same constant: x-z mean of the last y row is 0).
    long r0 = stats.allreduces, h0 = stats.haloCalls, a0 = stats.alltoalls;
    mg.solve(r, pm);
    const long cyc = mg.cycles(), red = stats.allreduces - r0, halos = stats.haloCalls - h0, a2a = stats.alltoalls - a0;
    const double rho = std::pow(mg.lastResidual(), 1.0 / double(cyc));   // mean residual reduction per V-cycle
    char buf[200];
    const double err = maxAbsDiff(pm, d, gpf) / scale;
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
    report(d, "V(2,1) convergence factor below 0.2", rho < 0.2, buf);   // the 1-rank factor on every layout (A-015): 0.113 on
                                                                       // 60x76x90, 0.132 on 40x50x30 (0.39-0.57 before)
    std::snprintf(buf, sizeof buf, " (%ld all-to-alls, %ld reductions = cycles + 0 extra, %ld halo exchanges)", a2a, red,
                  halos);
    const long gathers = mg.coarsestRanks() > 1 ? cyc : 0;   // the coarsest level's all-gather counts as a reduction, on its ranks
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
        const long nred = stats.allreduces - rr0 - (mf.coarsestRanks() > 1 ? 8 : 0);
        const double e4 = maxAbsDiff(p4, d, gpf) / scale;
        std::snprintf(buf, sizeof buf, " (cycles %ld, reductions %ld, max error %.2e relative ~ %.3f^4)", mf.cycles(), nred, e4,
                      std::pow(e4, 0.25));
        report(d, "fixed 4 cycles: 2 solves x 4 cycles, 1 reduction per solve, error < 0.7^4", mf.cycles() == 8 && nred == 2 &&
               e4 < std::pow(0.7, 4), buf);
    }

    // 3b. Layout independence (A-015): on any px x 1 x pz grid the hierarchy and the cycle are the 1-rank solver's (coarse
    // levels agglomerated onto fewer ranks when a block does not divide), so a fixed number of cycles from zero gives the 1-rank
    // result up to round-off, for V- and W-cycles. Without agglomeration the layouts differed by about rho^2.
    {
        const Decomp dS = makeDecomp(MPI_COMM_SELF, chan::sizes(g), {true, false, true}, {1, 1, 1});
        Field ptS(dS.n), rS(dS.n), pS(dS.n), pL(d.n);
        ptS.setInterior([&](int i, int j, int k) { return noise(i, j, k); });
        exchange({&ptS}, dS);
        chan::applyPressureLaplacian(ptS, rS, g, dS);
        for (int gam : {1, 2}) {
            MgOptions f;
            f.tol = 0;
            f.maxCycles = 2;
            f.gamma = gam;
            f.warm = false;
            PoissonMG ms(dS, dx, dz, a, b, c, f), ml(d, dx, dz, a, b, c, f);
            ms.solve(rS, pS);
            ml.solve(r, pL);
            const std::vector<double> gS = toGlobal(pS, dS);
            double sc = 0;
            for (double v : gS) sc = std::max(sc, std::fabs(v));
            const double e = maxAbsDiff(pL, d, gS) / sc;
            char b2[512];
            std::snprintf(b2, sizeof b2, " (max difference %.2e relative; levels %s)", e, ml.describe().c_str());
            report(d, gam == 1 ? "layout independence: 2 fixed V-cycles = the 1-rank solver's"
                               : "layout independence: 2 fixed W-cycles = the 1-rank solver's",
                   e < 1e-12, b2);
        }
    }

    // 3c. Mixed precision (A-016): FP32 cycles on the correction from the FP64 residual. (i) To a tight tolerance it reaches the
    // FP64 solution at the FP64 rate (iterative refinement: the FP32 rounding of each correction is removed by the next residual);
    // (ii) 2 fixed cycles differ from FP64's by FP32 rounding only; (iii) still layout independent; (iv) fewer halo bytes.
    {
        MgOptions m = o;
        m.mixed = true;
        m.warm = false;
        PoissonMG mm(d, dx, dz, a, b, c, m);
        Field px(d.n);
        mm.solve(r, px);
        const double em = maxAbsDiff(px, d, gpf) / scale;
        const double rhom = std::pow(mm.lastResidual(), 1.0 / double(mm.cycles()));
        std::snprintf(buf, sizeof buf, " (%ld cycles to %.1e, %.3f per cycle vs FP64 %.3f, max |phi - phi_fft| %.2e relative)",
                      mm.cycles(), mm.lastResidual(), rhom, rho, em);
        report(d, "mixed precision converges to the direct solution at the FP64 rate", mm.capped() == 0 && em < 1e-6 &&
               std::fabs(rhom - rho) < 0.02, buf);
        MgOptions f;
        f.tol = 0;
        f.maxCycles = 2;
        f.warm = false;
        MgOptions fm = f;
        fm.mixed = true;
        PoissonMG md(d, dx, dz, a, b, c, f), mx(d, dx, dz, a, b, c, fm);
        Field pd(d.n), pmx(d.n);
        const long hb0 = stats.haloBytes;
        md.solve(r, pd);
        const long hb1 = stats.haloBytes;
        mx.solve(r, pmx);
        const long hb2 = stats.haloBytes;
        const std::vector<double> gd = toGlobal(pd, d);
        double sd = 0;
        for (double v : gd) sd = std::max(sd, std::fabs(v));
        const double e2 = maxAbsDiff(pmx, d, gd) / sd;
        std::snprintf(buf, sizeof buf, " (max difference %.2e relative)", e2);
        report(d, "mixed precision: 2 fixed cycles = FP64's to FP32 rounding", e2 < 1e-5, buf);
        const Decomp dS = makeDecomp(MPI_COMM_SELF, chan::sizes(g), {true, false, true}, {1, 1, 1});
        Field ptS(dS.n), rS(dS.n), pS(dS.n);
        ptS.setInterior([&](int i, int j, int k) { return noise(i, j, k); });
        exchange({&ptS}, dS);
        chan::applyPressureLaplacian(ptS, rS, g, dS);
        PoissonMG ms(dS, dx, dz, a, b, c, fm);
        ms.solve(rS, pS);
        const std::vector<double> gS = toGlobal(pS, dS);
        double sc = 0;
        for (double v : gS) sc = std::max(sc, std::fabs(v));
        const double e = maxAbsDiff(pmx, d, gS) / sc;
        std::snprintf(buf, sizeof buf, " (max difference %.2e relative)", e);
        report(d, "layout independence: 2 fixed mixed V-cycles = the 1-rank solver's", e < 1e-12, buf);
        if (d.rank == 0)
            std::printf("info: halo bytes on rank 0 for one solve of 2 fixed cycles: FP64 %ld, mixed %ld (%.2f)\n", hb1 - hb0,
                        hb2 - hb1, hb1 > hb0 ? double(hb2 - hb1) / double(hb1 - hb0) : 0.0);
    }

    // 3d. Per-kernel timers (A-020): turning them on changes no value; the kernels are exclusive (none negative, so nothing is
    // counted twice) and sum to the solve time; without timers every kernel reads 0.
    {
        MgOptions f;
        f.tol = 0;
        f.maxCycles = 2;
        f.warm = false;
        MgOptions ft = f;
        ft.timers = true;
        PoissonMG m0(d, dx, dz, a, b, c, f), m1(d, dx, dz, a, b, c, ft);
        Field p0(d.n), p1(d.n);
        for (int rep = 0; rep < 3; ++rep) {
            m0.solve(r, p0);
            m1.solve(r, p1);
        }
        const double e = maxAbsDiff(p1, d, toGlobal(p0, d));
        double sum = 0, mn = 1e300, off = m0.solveSeconds();
        for (int k = 0; k < PoissonMG::kNumKernels; ++k) {
            sum += m1.kernelSeconds(k);
            mn = std::min(mn, m1.kernelSeconds(k));
            off += std::fabs(m0.kernelSeconds(k));
        }
        const double tot = m1.solveSeconds();
        const bool seen = m1.kernelSeconds(PoissonMG::kGhosts) > 0 && m1.kernelSeconds(PoissonMG::kSmooth) > 0 &&
                          m1.kernelSeconds(PoissonMG::kResidual) > 0 &&
                          (f.fusedRestrict || m1.kernelSeconds(PoissonMG::kRestrict) > 0) &&   // A-031: fused into kResidual
                          m1.kernelSeconds(PoissonMG::kProlong) > 0;
        std::snprintf(buf, sizeof buf, " (difference %.1e, smallest kernel %.1e s, kernels %.6f s vs solve %.6f s)", e, mn, sum, tot);
        report(d, "kernel timers: same values, exclusive, sum to the solve time, zero when off",
               e == 0 && mn >= -1e-9 && tot > 0 && std::fabs(sum - tot) <= 1e-9 * tot + 1e-12 && seen && off == 0, buf);
        // A-023: the per-level ghost split adds up to the ghosts kernel; calls are counted with timers off too
        double gsum = 0;
        long c0 = 0, c1 = 0;
        for (const auto& lg : m1.ghostSplit()) {
            gsum += lg.seconds;
            c1 += lg.calls;
        }
        for (const auto& lg : m0.ghostSplit()) c0 += lg.calls;
        const double gk = m1.kernelSeconds(PoissonMG::kGhosts);
        std::snprintf(buf, sizeof buf, " (levels %.6f s vs ghosts kernel %.6f s; calls %ld with timers, %ld without)", gsum, gk, c1, c0);
        report(d, "ghost split per level: sums to the ghosts kernel, same calls with timers off",
               std::fabs(gsum - gk) <= 1e-9 * gk + 1e-12 && c1 == c0 && c1 > 0, buf);
        if (d.rank == 0) {
            std::printf("info: ghost exchange per level on rank 0 (level: global x-z, ranks, calls, us per call, MPI share):");
            for (const auto& lg : m1.ghostSplit())
                if (lg.calls)
                    std::printf(" [%dx%d, %d, %ld, %.1f, %.0f%%]", lg.nxG, lg.nzG, lg.px * lg.pz, lg.calls,
                                1e6 * lg.seconds / double(lg.calls), lg.seconds > 0 ? 100.0 * lg.mpiSeconds / lg.seconds : 0.0);
            std::printf("\n");
        }
        if (d.rank == 0) {
            std::printf("info: kernel shares on rank 0, 3 solves of 2 fixed V(%d,%d) cycles:", f.pre, f.post);
            for (int k = 0; k < PoissonMG::kNumKernels; ++k)
                std::printf(" %s %.1f%%", PoissonMG::kernelName(k), 100.0 * m1.kernelSeconds(k) / tot);
            std::printf(" (comm %.1f%%)\n", 100.0 * m1.commSeconds() / tot);
        }
    }

    // 3e. A-030: each sweep's two colours in one pass (fusedSmooth) gives bitwise the two-pass result, with the same exchanges:
    // FP64 and mixed, 2 fixed cycles from zero, then warm solves to a tolerance (every pre and post pair, phiZero or not).
    {
        bool same = true;
        long calls[2] = {0, 0};
        double worst = 0;
        for (int mixed = 0; mixed < 2; ++mixed) {
            MgOptions f;
            f.tol = 0;
            f.maxCycles = 2;
            f.warm = false;
            f.mixed = mixed == 1;
            MgOptions w = f;
            w.tol = 1e-8;
            w.maxCycles = 40;
            w.warm = true;
            MgOptions f0 = f, f1 = f, w0 = w, w1 = w;
            f0.fusedSmooth = w0.fusedSmooth = false;
            f1.fusedSmooth = w1.fusedSmooth = true;
            f1.fuseMinBytes = w1.fuseMinBytes = 0;   // every level that can be fused is (the test meshes are small)
            PoissonMG s0(d, dx, dz, a, b, c, f0), s1(d, dx, dz, a, b, c, f1), t0(d, dx, dz, a, b, c, w0),
                t1(d, dx, dz, a, b, c, w1);
            Field p0(d.n), p1(d.n), q0(d.n), q1(d.n);
            const long g0 = stats.haloCalls;
            s0.solve(r, p0);
            t0.solve(r, q0);
            t0.solve(r, q0, 0.5);
            const long g1 = stats.haloCalls;
            s1.solve(r, p1);
            t1.solve(r, q1);
            t1.solve(r, q1, 0.5);
            const long g2 = stats.haloCalls;
            calls[0] += g1 - g0;
            calls[1] += g2 - g1;
            const double e = std::max(maxAbsDiff(p1, d, toGlobal(p0, d)), maxAbsDiff(q1, d, toGlobal(q0, d)));
            worst = std::max(worst, e);
            same = same && e == 0 && t1.cycles() == t0.cycles();
        }
        std::snprintf(buf, sizeof buf, " (largest difference %.1e; halo exchanges %ld fused, %ld two-pass)", worst, calls[1],
                      calls[0]);
        report(d, "fused smoothing (A-030) = two-pass smoothing, bitwise, same exchanges", same && calls[0] == calls[1], buf);
    }

    // 3f. A-031: the residual restricted row by row (fusedRestrict) gives bitwise the two-pass result, with the same exchanges
    // (FP64 and mixed, 2 fixed cycles from zero, then warm solves to a tolerance; agglomerated levels keep two passes).
    {
        bool same = true;
        long calls[2] = {0, 0};
        double worst = 0;
        for (int mixed = 0; mixed < 2; ++mixed) {
            MgOptions f;
            f.tol = 0;
            f.maxCycles = 2;
            f.warm = false;
            f.mixed = mixed == 1;
            MgOptions w = f;
            w.tol = 1e-8;
            w.maxCycles = 40;
            w.warm = true;
            MgOptions f0 = f, f1 = f, w0 = w, w1 = w;
            f0.fusedRestrict = w0.fusedRestrict = false;
            f1.fusedRestrict = w1.fusedRestrict = true;
            PoissonMG s0(d, dx, dz, a, b, c, f0), s1(d, dx, dz, a, b, c, f1), t0(d, dx, dz, a, b, c, w0),
                t1(d, dx, dz, a, b, c, w1);
            Field p0(d.n), p1(d.n), q0(d.n), q1(d.n);
            const long g0 = stats.haloCalls;
            s0.solve(r, p0);
            t0.solve(r, q0);
            t0.solve(r, q0, 0.5);
            const long g1 = stats.haloCalls;
            s1.solve(r, p1);
            t1.solve(r, q1);
            t1.solve(r, q1, 0.5);
            const long g2 = stats.haloCalls;
            calls[0] += g1 - g0;
            calls[1] += g2 - g1;
            const double e = std::max(maxAbsDiff(p1, d, toGlobal(p0, d)), maxAbsDiff(q1, d, toGlobal(q0, d)));
            worst = std::max(worst, e);
            same = same && e == 0 && t1.cycles() == t0.cycles();
        }
        std::snprintf(buf, sizeof buf, " (largest difference %.1e; halo exchanges %ld fused, %ld two-pass)", worst, calls[1],
                      calls[0]);
        report(d, "fused residual-restriction (A-031) = two passes, bitwise, same exchanges", same && calls[0] == calls[1], buf);
    }

    // 3g. A-039: the correction interpolated into the fine ghosts too (ghostInterp) gives bitwise the result of exchanging them
    // before post-smoothing. Exchanges: on every rank, the calls with MPI drop by exactly the skips the solver counts (ghostSkips:
    // one per post-smoothing on a level fed by a coarsened, not agglomerated, level, where the level has MPI neighbours). Ranks
    // whose levels are all fed by agglomeration (or idle there) save nothing, so "fewer" is not required per rank. FP64 and mixed,
    // fused and two-pass smoothing, 2 fixed V-cycles from zero, then warm solves to a tolerance; and W-cycles.
    {
        bool same = true;
        long calls[2] = {0, 0}, skips = 0;
        double worst = 0;
        for (int mode = 0; mode < 6; ++mode) {
            MgOptions f;
            f.tol = 0;
            f.maxCycles = 2;
            f.warm = false;
            f.mixed = mode % 2 == 1;
            f.fusedSmooth = mode / 2 != 1;
            f.fuseMinBytes = 0;
            if (mode >= 4) f.gamma = 2;
            MgOptions w = f;
            w.tol = 1e-8;
            w.maxCycles = 40;
            w.warm = true;
            MgOptions f0 = f, f1 = f, w0 = w, w1 = w;
            f0.ghostInterp = w0.ghostInterp = false;
            f1.ghostInterp = w1.ghostInterp = true;
            PoissonMG s0(d, dx, dz, a, b, c, f0), s1(d, dx, dz, a, b, c, f1), t0(d, dx, dz, a, b, c, w0),
                t1(d, dx, dz, a, b, c, w1);
            Field p0(d.n), p1(d.n), q0(d.n), q1(d.n);
            const long g0 = stats.haloCalls;
            s0.solve(r, p0);
            t0.solve(r, q0);
            t0.solve(r, q0, 0.5);
            const long g1 = stats.haloCalls;
            s1.solve(r, p1);
            t1.solve(r, q1);
            t1.solve(r, q1, 0.5);
            const long g2 = stats.haloCalls;
            calls[0] += g1 - g0;
            calls[1] += g2 - g1;
            skips += s1.ghostSkips() + t1.ghostSkips();
            const double e = std::max(maxAbsDiff(p1, d, toGlobal(p0, d)), maxAbsDiff(q1, d, toGlobal(q0, d)));
            worst = std::max(worst, e);
            const bool ok = e == 0 && t1.cycles() == t0.cycles();
            if (!ok)
                std::printf("info: A-039 mode %d rank %d: difference %.1e, cycles %ld without, %ld with\n", mode, d.rank, e,
                            t0.cycles(), t1.cycles());
            same = same && ok;
        }
        const double saved = gSum(double(skips), d);
        std::snprintf(buf, sizeof buf,
                      " (largest difference %.1e; exchanges on rank 0: %ld with, %ld without, %ld skipped;"
                      " all ranks: %.0f skipped)",
                      worst, calls[1], calls[0], skips, saved);
        report(d, "correction into the ghosts (A-039) = exchange before post-smoothing, bitwise, exchanges drop by the skips",
               same && calls[0] - calls[1] == skips && skips >= 0, buf);
    }

    // 3h. A-042: values summed over the ranks in the solve's last reduction (sumAlso) instead of all-reduces of their own: phi
    // bitwise the same, the same global sums (exact here: small integers and quarters), the same cycles, and one all-reduce fewer per
    // value per solve. Fixed cycles and to a tolerance.
    {
        bool same = true;
        long calls[2] = {0, 0};
        double worst = 0, sumErr = 0;
        for (int mode = 0; mode < 2; ++mode) {
            MgOptions mo;
            mo.tol = mode == 0 ? 0 : 1e-8;
            mo.maxCycles = mode == 0 ? 2 : 40;
            PoissonMG s0(d, dx, dz, a, b, c, mo), s1(d, dx, dz, a, b, c, mo);
            Field p0(d.n), p1(d.n);
            const double loc[2] = {1.0 + d.rank, 0.25 * (d.rank + 1)};
            const long g0 = stats.allreduces;
            s0.solve(r, p0);
            const double sep[2] = {gSum(loc[0], d), gSum(loc[1], d)};
            const long g1 = stats.allreduces;
            double also[2] = {loc[0], loc[1]};
            s1.solve(r, p1, 1.0, also, 2);
            const long g2 = stats.allreduces;
            calls[0] += g1 - g0;
            calls[1] += g2 - g1;
            worst = std::max(worst, maxAbsDiff(p1, d, toGlobal(p0, d)));
            sumErr = std::max({sumErr, std::fabs(also[0] - sep[0]), std::fabs(also[1] - sep[1])});
            same = same && s1.cycles() == s0.cycles();
        }
        std::snprintf(buf, sizeof buf, " (phi difference %.1e, sums difference %.1e; all-reduces %ld vs %ld separate)", worst, sumErr,
                      calls[1], calls[0]);
        report(d, "values summed in the solve's last reduction (A-042) = separate all-reduces, phi bitwise, 2 fewer per solve",
               same && worst == 0 && sumErr == 0 && calls[0] - calls[1] == 4, buf);
    }

    // 3i. A-041: 2-deep ghosts with one exchange per sweep (caSmooth) give bitwise the 1-deep result. Every mode of 3g (FP64 and mixed;
    // the reference fused or two-pass; V- and W-cycles), with and without ghostInterp; 2 fixed cycles from zero, then warm solves to a
    // tolerance. Exchanges with MPI, summed over the ranks: fewer with caSmooth wherever a level has MPI neighbours, equal on 1 rank.
    {
        bool same = true;
        double worst = 0, tot[2] = {0, 0};
        for (int mode = 0; mode < 16; ++mode) {
            MgOptions f;
            f.tol = 0;
            f.maxCycles = 2;
            f.warm = false;
            f.mixed = mode % 2 == 1;
            f.fusedSmooth = (mode / 2) % 2 == 0;
            f.fuseMinBytes = 0;
            if ((mode / 4) % 2 == 1) f.gamma = 2;
            f.ghostInterp = mode / 8 == 0;
            MgOptions w = f;
            w.tol = 1e-8;
            w.maxCycles = 40;
            w.warm = true;
            MgOptions f0 = f, f1 = f, w0 = w, w1 = w;
            f1.caSmooth = w1.caSmooth = true;
            PoissonMG s0(d, dx, dz, a, b, c, f0), s1(d, dx, dz, a, b, c, f1), t0(d, dx, dz, a, b, c, w0),
                t1(d, dx, dz, a, b, c, w1);
            Field p0(d.n), p1(d.n), q0(d.n), q1(d.n);
            const long g0 = stats.haloCalls;
            s0.solve(r, p0);
            t0.solve(r, q0);
            t0.solve(r, q0, 0.5);
            const long g1 = stats.haloCalls;
            s1.solve(r, p1);
            t1.solve(r, q1);
            t1.solve(r, q1, 0.5);
            const long g2 = stats.haloCalls;
            tot[0] += double(g1 - g0);
            tot[1] += double(g2 - g1);
            const double e = std::max(maxAbsDiff(p1, d, toGlobal(p0, d)), maxAbsDiff(q1, d, toGlobal(q0, d)));
            worst = std::max(worst, e);
            const bool ok = e == 0 && t1.cycles() == t0.cycles();
            if (!ok)
                std::printf("info: A-041 mode %d rank %d: difference %.1e, cycles %ld 1-deep, %ld 2-deep\n", mode, d.rank, e,
                            t0.cycles(), t1.cycles());
            same = same && ok;
        }
        const double all0 = gSum(tot[0], d), all1 = gSum(tot[1], d);
        const bool fewer = d.dims[0] * d.dims[2] > 1 ? all1 < all0 : all1 == all0;
        std::snprintf(buf, sizeof buf, " (largest difference %.1e; exchanges with MPI, all ranks: %.0f 2-deep vs %.0f 1-deep, %.1f %%)",
                      worst, all1, all0, all0 > 0 ? 100.0 * (all1 - all0) / all0 : 0.0);
        report(d, "2-deep ghosts, one exchange per sweep (A-041) = 1-deep, bitwise, fewer exchanges", same && fewer, buf);
    }

    // 3k. A-053: the first fixed cycle's correction kept in FP32 (e1Fp32; mixed, zero guess, 2 fixed cycles) gives bitwise the result
    // of forming the FP64 phi = 0 + e1, with the same exchanges (that one in FP32: fewer halo bytes where it has MPI neighbours). Every
    // mixed mode: fused or two-pass smoothing, V- and W-cycles, with and without ghostInterp, 1- and 2-deep ghosts. Two solves with
    // different rhs per solver, so the second runs on the swapped arrays. A warm start or a tolerance never takes the path (3a-3j).
    {
        bool same = true;
        double worst = 0, tot[2] = {0, 0}, byt[2] = {0, 0};
        Field r2(d.n);
        for (int k = 0; k < d.n[2]; ++k)
            for (int j = 0; j < d.n[1]; ++j)
                for (int i = 0; i < d.n[0]; ++i) r2(i, j, k) = 0.5 * r(i, j, k) - 0.25 * r(i, j, d.n[2] - 1 - k);
        for (int mode = 0; mode < 16; ++mode) {
            MgOptions f;
            f.tol = 0;
            f.maxCycles = 2;
            f.warm = false;
            f.mixed = true;
            f.fusedSmooth = mode % 2 == 0;
            f.fuseMinBytes = 0;
            if ((mode / 2) % 2 == 1) f.gamma = 2;
            f.ghostInterp = (mode / 4) % 2 == 0;
            f.caSmooth = mode / 8 == 1;
            MgOptions f0 = f, f1 = f;
            f0.e1Fp32 = false;
            f1.e1Fp32 = true;
            PoissonMG s0(d, dx, dz, a, b, c, f0), s1(d, dx, dz, a, b, c, f1);
            Field p0(d.n), p1(d.n), q0(d.n), q1(d.n);
            const long g0 = stats.haloCalls, b0 = stats.haloBytes;
            s0.solve(r, p0);
            s0.solve(r2, q0);
            const long g1 = stats.haloCalls, b1 = stats.haloBytes;
            s1.solve(r, p1);
            s1.solve(r2, q1);
            const long g2 = stats.haloCalls, b2 = stats.haloBytes;
            tot[0] += double(g1 - g0);
            tot[1] += double(g2 - g1);
            byt[0] += double(b1 - b0);
            byt[1] += double(b2 - b1);
            const double e = std::max(maxAbsDiff(p1, d, toGlobal(p0, d)), maxAbsDiff(q1, d, toGlobal(q0, d)));
            worst = std::max(worst, e);
            if (e != 0) std::printf("info: A-053 mode %d rank %d: difference %.1e\n", mode, d.rank, e);
            same = same && e == 0;
        }
        const double c0 = gSum(tot[0], d), c1 = gSum(tot[1], d), y0 = gSum(byt[0], d), y1 = gSum(byt[1], d);
        const bool fewer = d.dims[0] * d.dims[2] > 1 ? y1 < y0 : y1 == y0;
        std::snprintf(buf, sizeof buf, " (largest difference %.1e; exchanges with MPI %.0f vs %.0f; halo bytes %.0f FP32 e1 vs %.0f)", worst,
                      c1, c0, y1, y0);
        report(d, "first cycle's correction kept in FP32 (A-053) = FP64 phi = 0 + e1, bitwise, same exchanges", same && c0 == c1 && fewer,
               buf);
    }

    // 3j. A-043: merge groups of at least 4 per direction (aggGroup 4) instead of the smallest divisible group: the same hierarchy
    // and arithmetic on fewer agglomeration steps, so 2 fixed cycles from zero and warm solves to a tolerance give the default's
    // result (FP64 and mixed; V- and W-cycles), with the same cycle counts, and the 1-rank solver's up to round-off (3b).
    // Agglomeration steps (rank 0: the whole chain): never more than the default's; fewer where a direction has >= 4 ranks to merge
    // twice by 2 (e.g. 4x1x2: 1 vs 2 when only x agglomerates; 4x1x4: 1 vs 2), the same where no group of 4 divides (2x1x3).
    {
        bool same = true;
        double worst = 0;
        int st[2] = {0, 0};
        for (int mode = 0; mode < 4; ++mode) {
            MgOptions f;
            f.tol = 0;
            f.maxCycles = 2;
            f.warm = false;
            f.mixed = mode % 2 == 1;
            if (mode / 2 == 1) f.gamma = 2;
            MgOptions w = f;
            w.tol = 1e-8;
            w.maxCycles = 40;
            w.warm = true;
            MgOptions f1 = f, w1 = w;
            f1.aggGroup = w1.aggGroup = 4;
            PoissonMG s0(d, dx, dz, a, b, c, f), s1(d, dx, dz, a, b, c, f1), t0(d, dx, dz, a, b, c, w), t1(d, dx, dz, a, b, c, w1);
            Field p0(d.n), p1(d.n), q0(d.n), q1(d.n);
            s0.solve(r, p0);
            t0.solve(r, q0);
            t0.solve(r, q0, 0.5);
            s1.solve(r, p1);
            t1.solve(r, q1);
            t1.solve(r, q1, 0.5);
            const double e = std::max(maxAbsDiff(p1, d, toGlobal(p0, d)), maxAbsDiff(q1, d, toGlobal(q0, d)));
            worst = std::max(worst, e);
            const bool ok = e < 1e-12 && t1.cycles() == t0.cycles();
            if (!ok)
                std::printf("info: A-043 mode %d rank %d: difference %.1e, cycles %ld default, %ld aggGroup 4\n", mode, d.rank, e,
                            t0.cycles(), t1.cycles());
            same = same && ok;
            st[0] = s0.aggSteps();
            st[1] = s1.aggSteps();
            if (mode == 0 && d.rank == 0) std::printf("info: A-043 levels, aggGroup 4: %s\n", s1.describe().c_str());
        }
        const bool fewer = d.rank != 0 || st[1] <= st[0];   // rank 0 holds the whole chain (fewer needs >= 4 ranks across a direction)
        std::snprintf(buf, sizeof buf, " (largest difference %.1e; agglomeration steps on rank 0: %d with aggGroup 4 vs %d)", worst,
                      st[1], st[0]);
        report(d, "merge groups of 4 per direction (A-043) = the default's result, no more agglomeration steps", same && fewer, buf);
    }

    // 3l. A-054 (external review ITEM 3): the levels whose x-z shift FP32 cannot carry run in FP64. (i) This mesh has none (fp64From
    // -1), so every mixed solve above takes the code path as before. (ii) The weak problem at large p, emulated by scaling dx and dz
    // by s so that level 0's ratio 2 (cx + cz) / max |b_j| is 2 x mg_fp64_shift (coarser levels fall below it): a hand-off level
    // exists (on rank 0, which holds the whole chain; a rank whose chain ends before it never visits it); the mixed residual after 2 and 8 cycles is within 1.5x and 4x of FP64's; 2 fixed mixed cycles give the 1-rank
    // solver's result on this layout (the FP64 levels' halos match on every rank). Without the fix (mg_fp64_shift 0) the residuals
    // are printed for information. (iii) mg_fp64_shift 1 puts level 0 below it: mixed off, bitwise the FP64 solver's result.
    {
        double bmax = 0;
        for (double v : b) bmax = std::max(bmax, std::fabs(v));
        MgOptions f;
        f.tol = 0;
        f.maxCycles = 2;
        f.warm = false;
        MgOptions fm = f;
        fm.mixed = true;
        PoissonMG m0(d, dx, dz, a, b, c, fm);
        const bool none = m0.fp64From() == -1 && m0.mixed();
        const double s = std::sqrt(2.0 * (1.0 / (dx * dx) + 1.0 / (dz * dz)) / (bmax * 2.0 * fm.fp64Shift));
        const double sx = s * dx, sz = s * dz;
        auto relres = [&](bool mixed, double shift, int cycles, int* from) {   // residual after exactly `cycles` cycles from zero
            MgOptions o2;
            o2.tol = 1e-300;
            o2.maxCycles = cycles;
            o2.warm = false;
            o2.mixed = mixed;
            o2.fp64Shift = shift;
            PoissonMG m(d, sx, sz, a, b, c, o2);
            Field q(d.n);
            m.solve(r, q);
            if (from) *from = m.fp64From();
            return m.lastResidual();
        };
        int from = -2, from0 = -2;
        const double d2 = relres(false, 0, 2, nullptr), d8 = relres(false, 0, 8, nullptr);
        const double x2 = relres(true, fm.fp64Shift, 2, &from), x8 = relres(true, fm.fp64Shift, 8, nullptr);
        const double o2r = relres(true, 0, 2, &from0), o8r = relres(true, 0, 8, nullptr);
        if (d.rank == 0)
            std::printf("info: A-054 dx, dz x %.1f: residual after 2 / 8 cycles: FP64 %.3e / %.3e, mixed %.3e / %.3e (FP64 from "
                        "level %d), mixed without the fix %.3e / %.3e\n", s, d2, d8, x2, x8, from, o2r, o8r);
        const bool conv = (d.rank != 0 || from > 0) && from0 == -1 && x2 <= 1.5 * d2 && x8 <= 4.0 * d8 + 1e-15;
        // layout independence of the hand-off: 2 fixed mixed cycles here = the 1-rank solver's
        MgOptions fs = fm;
        PoissonMG mx(d, sx, sz, a, b, c, fs);
        Field pmx(d.n);
        mx.solve(r, pmx);
        const Decomp dS = makeDecomp(MPI_COMM_SELF, chan::sizes(g), {true, false, true}, {1, 1, 1});
        Field ptS(dS.n), rS(dS.n), pS(dS.n);
        ptS.setInterior([&](int i, int j, int k) { return noise(i, j, k); });
        exchange({&ptS}, dS);
        chan::applyPressureLaplacian(ptS, rS, g, dS);   // compatible for any dx, dz: the left null vector is constant in x and z
        PoissonMG ms(dS, sx, sz, a, b, c, fs);
        ms.solve(rS, pS);
        const std::vector<double> gS = toGlobal(pS, dS);
        double sc = 0;
        for (double v : gS) sc = std::max(sc, std::fabs(v));
        const double el = maxAbsDiff(pmx, d, gS) / sc;
        // (iii) level 0 below the threshold: the FP64 solve
        MgOptions all = fm;
        all.fp64Shift = 1.0;
        PoissonMG ma(d, dx, dz, a, b, c, all), md(d, dx, dz, a, b, c, f);
        Field pa(d.n), pd(d.n);
        ma.solve(r, pa);
        md.solve(r, pd);
        const double e0 = maxAbsDiff(pa, d, toGlobal(pd, d));
        std::snprintf(buf, sizeof buf, " (this mesh: %s; scaled: FP64 from level %d, 2-cycle residual %.2fx FP64, 1-rank difference "
                      "%.1e; level 0 below: mixed %s, difference %.1e)", none ? "no FP64 level" : "AN FP64 LEVEL", from,
                      d2 > 0 ? x2 / d2 : 0.0, el, ma.mixed() ? "on" : "off", e0);
        report(d, "FP64 levels where FP32 loses the x-z shift (A-054): none here; FP64 convergence when scaled; layout independent",
               none && conv && el < 1e-12 && !ma.mixed() && e0 == 0.0, buf);
    }

    // 3m. A-061 (A1): FP64 levels (A-054) with 2-deep ghosts (caSmooth) give bitwise the 1-deep result, as 3i does without FP64
    // levels. Its own mesh, 24 x Ny x 60 with dx = dz scaled as in 3l so that the hand-off level is level 1 (12 x 30: even global
    // counts, so it sweeps 2-deep; the case grid's level 1, 20 x 15, does not, and never reaches the code path); every mixed mode:
    // V- and W-cycles, fused or two-pass smoothing, with and without ghostInterp; 2 fixed cycles from zero, then warm solves to a
    // tolerance. Before the fix a W-cycle's second visit of the hand-off level copied the FP32 rhs (its first ring never exchanged)
    // over the FP64 one while keeping the flag that says the ring is fresh, so 2-deep smoothing read a stale rhs ring there. Also:
    // the W-cycle's 2-cycle residual with 2-deep ghosts is within 1.5x of the FP64 solver's (the all-FP64 reference).
    {
        const std::array<int, 3> gm{24, d.gn[1], 60};   // x over 1, 2, 4 ranks and z over 1, 2, 3, 5, 6 (run_tests.sh's layouts)
        const Decomp dm = makeDecomp(MPI_COMM_WORLD, gm, {true, false, true}, {d.dims[0], 1, d.dims[2]});
        double bmax = 0;
        for (double v : b) bmax = std::max(bmax, std::fabs(v));
        const double hm = 0.1, s = std::sqrt(2.0 * (2.0 / (hm * hm)) / (bmax * 2.0 * MgOptions{}.fp64Shift));
        const double sx = s * hm, sz = s * hm, cx = 1.0 / (sx * sx), cz = 1.0 / (sz * sz);
        Field rm(dm.n);   // A(noise) with the multigrid's operator: compatible by construction
        rm.setInterior([&](int i, int j, int k) {
            const int I = dm.off[0] + i, K = dm.off[2] + k;
            auto P = [&](int ii, int jj, int kk) { return noise((ii + gm[0]) % gm[0], jj, (kk + gm[2]) % gm[2]); };
            double v = cx * (P(I + 1, j, K) + P(I - 1, j, K)) + cz * (P(I, j, K + 1) + P(I, j, K - 1)) +
                       (b[size_t(j)] - 2.0 * (cx + cz)) * P(I, j, K);
            if (j > 0) v += a[size_t(j)] * P(I, j - 1, K);
            if (j + 1 < gm[1]) v += c[size_t(j)] * P(I, j + 1, K);
            return v;
        });
        bool same = true, handoff = true;
        double worst = 0, ratio = 0;
        for (int mode = 0; mode < 8; ++mode) {
            MgOptions f;
            f.tol = 0;
            f.maxCycles = 2;
            f.warm = false;
            f.mixed = true;
            f.fusedSmooth = mode % 2 == 0;
            f.fuseMinBytes = 0;
            if ((mode / 2) % 2 == 1) f.gamma = 2;
            f.ghostInterp = mode / 4 == 0;
            MgOptions w = f;
            w.tol = 1e-8;
            w.maxCycles = 40;
            w.warm = true;
            MgOptions f0 = f, f1 = f, w0 = w, w1 = w;
            f1.caSmooth = w1.caSmooth = true;
            PoissonMG s0(dm, sx, sz, a, b, c, f0), s1(dm, sx, sz, a, b, c, f1), t0(dm, sx, sz, a, b, c, w0), t1(dm, sx, sz, a, b, c, w1);
            handoff = handoff && (d.rank != 0 || s1.fp64From() == 1);
            Field p0(dm.n), p1(dm.n), q0(dm.n), q1(dm.n);
            s0.solve(rm, p0);
            s1.solve(rm, p1);
            t0.solve(rm, q0);
            t0.solve(rm, q0, 0.5);
            t1.solve(rm, q1);
            t1.solve(rm, q1, 0.5);
            const double e = std::max(maxAbsDiff(p1, dm, toGlobal(p0, dm)), maxAbsDiff(q1, dm, toGlobal(q0, dm)));
            worst = std::max(worst, e);
            const bool ok = e == 0 && t1.cycles() == t0.cycles();
            if (!ok)
                std::printf("info: A-061 A1 mode %d rank %d: difference %.1e, cycles %ld 1-deep, %ld 2-deep\n", mode, d.rank, e,
                            t0.cycles(), t1.cycles());
            same = same && ok;
            if (f.gamma == 2 && f.fusedSmooth && f.ghostInterp) {   // the W-cycle with 2-deep ghosts against the FP64 solver
                MgOptions x = f1, y = f1;
                x.tol = y.tol = 1e-300;
                y.mixed = false;
                PoissonMG mx(dm, sx, sz, a, b, c, x), my(dm, sx, sz, a, b, c, y);
                Field px(dm.n), py(dm.n);
                mx.solve(rm, px);
                my.solve(rm, py);
                ratio = my.lastResidual() > 0 ? mx.lastResidual() / my.lastResidual() : 0.0;
            }
        }
        std::snprintf(buf, sizeof buf, " (largest difference %.1e; W-cycle 2-deep: 2-cycle residual %.2fx the FP64 solver's)", worst,
                      ratio);
        report(d, "FP64 levels with 2-deep ghosts (A-061 A1) = 1-deep, bitwise, V and W; W converges as FP64",
               same && handoff && ratio > 0 && ratio <= 1.5, buf);
    }

    // 3n. A-061 (A2): one cell in y. The (0, 0) mode's equation is then 0 = 0; it used to divide by a zero pivot (NaN everywhere).
    // Multigrid (FP64 to a tolerance; on this run's x-z layout) and the direct solver (on one rank) agree, and the result is finite.
    {
        const std::array<int, 3> gn1{24, 1, 120};   // x over 1, 2, 4 ranks and z over 1, 2, 3, 5, 6 (the layouts of run_tests.sh)
        const Decomp d1 = makeDecomp(MPI_COMM_WORLD, gn1, {true, false, true}, {d.dims[0], 1, d.dims[2]});
        const Decomp dS = makeDecomp(MPI_COMM_SELF, gn1, {true, false, true}, {1, 1, 1});
        const std::vector<double> a1{0.0}, b1{0.0}, c1{0.0};
        const double h1 = 0.25;
        double mean = 0;
        for (int k = 0; k < gn1[2]; ++k)
            for (int i = 0; i < gn1[0]; ++i) mean += noise(i, 0, k);
        mean /= double(gn1[0]) * gn1[2];
        auto rhs1 = [&](const Decomp& dd, Field& f) {   // zero mean: compatible
            f.setInterior([&](int i, int j, int k) { return noise(dd.off[0] + i, j, dd.off[2] + k) - mean; });
        };
        Field rM(d1.n), pM(d1.n), rS(dS.n), pS(dS.n);
        rhs1(d1, rM);
        rhs1(dS, rS);
        MgOptions o1;
        o1.tol = 1e-12;
        o1.maxCycles = 200;
        o1.warm = false;
        PoissonMG m1(d1, h1, h1, a1, b1, c1, o1);
        m1.solve(rM, pM);
        PoissonFFT f1(dS, h1, h1, a1, b1, c1);
        f1.solve(rS, pS);
        std::vector<double> gS = toGlobal(pS, dS), gM = toGlobal(pM, d1);
        double sc = 0, mS = 0, mM = 0;
        bool finite = true;
        for (size_t q = 0; q < gS.size(); ++q) {
            finite = finite && std::isfinite(gS[q]) && std::isfinite(gM[q]);
            sc = std::max(sc, std::fabs(gS[q]));
            mS += gS[q];
            mM += gM[q];
        }
        mS /= double(gS.size());
        mM /= double(gM.size());
        for (double& v : gS) v += mM - mS;   // the solvers fix the free constant differently
        const double e = finite && sc > 0 ? maxAbsDiff(pM, d1, gS) / sc : 1.0;
        std::snprintf(buf, sizeof buf, " (finite: %s; multigrid vs direct, constant removed: %.1e relative; %ld cycles)",
                      finite ? "yes" : "NO", e, m1.cycles());
        report(d, "one cell in y (A-061 A2): finite, multigrid = direct solver", finite && e < 1e-9, buf);
    }

    // 4. Time per solve (slowest rank): multigrid to 1e-6 (warm, as in a run) vs the direct solver. Information only.
    {
        MgOptions t;
        t.tol = 1e-6;
        t.warm = true;
        PoissonMG mt(d, dx, dz, a, b, c, t);
        Field q(d.n), qF(dF.n);
        const int reps = 20;
        auto timeIt = [&](auto&& f) {
            MPI_Barrier(d.comm);
            auto t0 = std::chrono::steady_clock::now();
            for (int n = 0; n < reps; ++n) f();
            return gMax(std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count() / reps, d);
        };
        const double tf = timeIt([&] { fft.solve(rF, qF); });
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
        struct Cfg { const char* name; int pre, post, gamma; double aniso; int maxFactor; bool mixed; };
        const Cfg cfgs[] = {{"V(1,1) f3", 1, 1, 1, 2.0, 3, false}, {"V(2,1) f3", 2, 1, 1, 2.0, 3, false},
                            {"V(2,2) f3", 2, 2, 1, 2.0, 3, false}, {"V(3,1) f3", 3, 1, 1, 2.0, 3, false},
                            {"V(1,1) f7", 1, 1, 1, 2.0, 7, false}, {"V(2,1) f7", 2, 1, 1, 2.0, 7, false},
                            {"V(2,1) mixed", 2, 1, 1, 2.0, 3, true}, {"V(1,1) mixed", 1, 1, 1, 2.0, 3, true}};
        Field q(d.n), qF(dF.n);
        const int reps = 10;
        MPI_Barrier(d.comm);
        auto t0 = std::chrono::steady_clock::now();
        for (int n = 0; n < reps; ++n) fft.solve(rF, qF);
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
                b0.mixed = k.mixed;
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
