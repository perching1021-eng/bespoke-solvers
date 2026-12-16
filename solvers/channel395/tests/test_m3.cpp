// Milestone 3 tests: staggered operators, RK3 + projection, flow-rate forcing.
//
//   test_m3 proj     <grid> <dims>                    projection makes div U = 0
//   test_m3 cfl      <grid> <dims>                    A-063 (C1): cfl() symmetric in y, per-cell Courant number, diffusion limit
//   test_m3 laminar  <grid16> <grid32> <dims>         steady laminar channel, 2nd order, forcing
//   test_m3 inviscid <grid> <dims> [mg_tol]           momentum exact, energy error ~ dt^3; with mg_tol: poisson.solver=mg at that
//                    tolerance, momentum checked, the energy error only reported (an inexact projection leaves div U != 0)
//   test_m3 decomp   <grid> <dims> <outdir> <label> [les] [mg] [recip] [precip] [tf32]   20 steps; same result on every layout
//                    (recip: A-049, precip: A-050; tf32: A-046's FP32 tendencies, compared to 1e-6 of max |U| and required above 1e-12;
//                    fused: A-051's fused stage, FP64 like the default)
//                    (label 1, or les1 with WALE on, is the 1-rank reference). With mg: poisson.solver=mg solved to 1e-12 on a
//                    px x 1 x pz grid (x split too, A-013), compared with the same 1-rank FFT reference to 1e-10 of max |U|,
//                    like the FFT layouts (A-015: the multigrid hierarchy and cycle are the same on every layout)
//   test_m3 last     <grid> <dims> <outdir> <label> <guess>  O-016: time.pressure_stages=last with guess previous |
//                    extrapolated | zero: 20 steps, one projection per step, div U at round-off after every step, bulk held,
//                    and the same result on every layout (label last-<guess>-1 is the 1-rank reference)
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <cstdio>
#include <cstring>
#include <string>
#include <vector>
#include "../src/case/channel.hpp"
#include "../src/core/comm.hpp"
#include "../src/core/fieldio.hpp"

using namespace core;
using chan::Channel;

static int nfail = 0;
static void report(const Decomp& d, const char* name, bool ok, const std::string& detail = "") {
    ok = gSum(ok ? 0.0 : 1.0, d) == 0.0;
    if (d.rank == 0) std::printf("%s %s%s\n", ok ? "PASS" : "FAIL", name, detail.c_str());
    if (!ok) ++nfail;
}
static std::string fmt(const char* f, double a, double b = 0, double c = 0) {
    char buf[200];
    std::snprintf(buf, sizeof buf, f, a, b, c);
    return buf;
}

static double noise(int gi, int gj, int gk, int comp) {
    uint64_t h = uint64_t(gi) * 0x9E3779B97F4A7C15ull ^ uint64_t(gj) * 0xC2B2AE3D27D4EB4Full ^
                 uint64_t(gk) * 0x165667B19E3779F9ull ^ uint64_t(comp + 1) * 0xD6E8FEB86659FD93ull;
    h ^= h >> 33; h *= 0xFF51AFD7ED558CCDull; h ^= h >> 33;
    return double(h >> 11) / double(1ull << 53) * 2.0 - 1.0;
}

static Decomp decompFor(const chan::Grid& g, const char* dims) {
    std::array<int, 3> dr{1, 0, 0};
    std::sscanf(dims, "%d,%d,%d", &dr[0], &dr[1], &dr[2]);
    return makeDecomp(MPI_COMM_WORLD, chan::sizes(g), {true, false, true}, dr);
}

static void banner(const Decomp& d, const char* what) {
    if (d.rank == 0)
        std::printf("%s: ranks %d, process grid %d x %d x %d, mesh %d x %d x %d\n", what, d.size, d.dims[0],
                    d.dims[1], d.dims[2], d.gn[0], d.gn[1], d.gn[2]);
}

// Random velocity (amplitude amp) on every unknown face; walls stay 0.
static void randomField(Channel& c, const Decomp& d, double amp) {
    for (int comp = 0; comp < 3; ++comp)
        c.U[comp].setInterior([&](int i, int j, int k) {
            if (comp == 1 && j < c.firstV()) return 0.0;
            return amp * noise(d.off[0] + i, d.off[1] + j, d.off[2] + k, comp);
        });
}

// ---------------------------------------------------------------- proj
static void testProj(const char* grid, const char* dims) {
    chan::Grid g = chan::readGrid(grid, MPI_COMM_WORLD);
    Decomp d = decompFor(g, dims);
    banner(d, "proj");
    chan::Params P;
    P.forcing = chan::Forcing::None;
    Channel c(d, g, P);
    randomField(c, d, 1.0);
    const double before = c.maxDiv();
    c.project(1.0);
    const double after = c.maxDiv();
    report(d, "projection: div U drops to round-off", after < 1e-12 * before,
           fmt(" (max |div| %.2e -> %.2e)", before, after));
    std::vector<double> u0 = c.U[0].v;
    c.project(1.0);   // already divergence-free: must change (almost) nothing
    double ch = 0;
    for (size_t n = 0; n < u0.size(); ++n) ch = std::max(ch, std::fabs(c.U[0].v[n] - u0[n]));
    ch = gMax(ch, d);
    report(d, "projection of a divergence-free field changes nothing", ch < 1e-12, fmt(" (max change %.2e)", ch));
}

// ---------------------------------------------------------------- cfl (A-063 C1)
// cfl() is pimpleFoam's per-cell Courant number (dt/2 times the sum of |u_f| / Delta over a cell's faces, per direction) or, if
// larger, the explicit-diffusion number dt nu max(4/dx^2 + 4/dy^2 + 4/dz^2) / 2.51. Before A-063 each face was divided by the cell
// above it: a field and its mirror image in y differed by up to the grading (1.104 per cell), one v face gave dt |v| / dy of the
// cell above (not / (2 dy) of the smaller neighbour), and there was no diffusion limit. Run on a y-split grid too (ghost faces).
static void testCfl(const char* grid, const char* dims) {
    chan::Grid g = chan::readGrid(grid, MPI_COMM_WORLD);
    Decomp d = decompFor(g, dims);
    banner(d, "cfl");
    chan::Params P;
    P.forcing = chan::Forcing::None;
    P.dt = 0.1;
    Channel c(d, g, P);
    const int Ny = d.gn[1];
    auto setField = [&](bool mirror) {
        for (int comp = 0; comp < 3; ++comp)
            c.U[comp].setInterior([&](int i, int j, int k) {
                const int gi = d.off[0] + i, gj = d.off[1] + j, gk = d.off[2] + k;
                if (comp == 1) {   // v at face gj; face 0 is the bottom wall, face Ny (a ghost row) the top wall
                    if (gj == 0) return 0.0;
                    return mirror ? -noise(gi, Ny - gj, gk, 1) : noise(gi, gj, gk, 1);
                }
                return noise(gi, mirror ? Ny - 1 - gj : gj, gk, comp);
            });
    };
    setField(false);
    c.fillGhosts();
    const double a = c.cfl();
    setField(true);
    c.fillGhosts();
    const double b = c.cfl();
    report(d, "cfl: a field and its mirror image in y give the same number", std::fabs(a / b - 1) < 1e-12,
           fmt(" (%.6f vs %.6f)", a, b));
    // one v face in the lower half, global face 3, at i = k = 0: dt |v| / (2 dy) of the smaller of its two cells (cell 2)
    for (int comp = 0; comp < 3; ++comp) c.U[comp].setInterior([](int, int, int) { return 0.0; });
    const int gf = 3;
    if (gf >= d.off[1] && gf < d.off[1] + d.n[1] && d.off[0] == 0 && d.off[2] == 0) c.U[1](0, gf - d.off[1], 0) = 1.0;
    c.fillGhosts();
    const double one = c.cfl();
    const double want = P.dt / (2 * std::min(g.ax[1].width[gf - 1], g.ax[1].width[gf]));
    report(d, "cfl: one v face gives dt |v| / (2 dy) of its smaller cell", std::fabs(one / want - 1) < 1e-13,
           fmt(" (%.6f, expected %.6f)", one, want));
    // U = 0: the diffusion number alone
    chan::Params Pv = P;
    Pv.nu = 1e-3;
    Channel cv(d, g, Pv);
    for (int comp = 0; comp < 3; ++comp) cv.U[comp].setInterior([](int, int, int) { return 0.0; });
    cv.fillGhosts();
    double wmin = 1e300;
    for (double w : g.ax[1].width) wmin = std::min(wmin, w);
    const double dv = Pv.dt * Pv.nu * (4 / (cv.dx() * cv.dx()) + 4 / (wmin * wmin) + 4 / (cv.dz() * cv.dz())) / 2.51;
    const double got = cv.cfl();
    report(d, "cfl: with U = 0 it is the explicit-diffusion number", std::fabs(got / dv - 1) < 1e-13,
           fmt(" (%.6f, expected %.6f)", got, dv));
}

// ---------------------------------------------------------------- laminar
// Discrete steady state of nu * (d2u/dy2) = -G with the solver's own stencil
// and mirror walls, solved serially (Thomas) as an independent reference.
static std::vector<double> steadyProfile(const chan::Grid& g, double nu, double G) {
    const chan::Axis& Y = g.ax[1];
    const int N = Y.N;
    std::vector<double> a(N), b(N), c(N), r(N, -G / nu), x(N);
    for (int j = 0; j < N; ++j) {
        const double hlo = (j == 0) ? Y.width[0] : Y.centre[j] - Y.centre[j - 1];
        const double hhi = (j == N - 1) ? Y.width[N - 1] : Y.centre[j + 1] - Y.centre[j];
        a[j] = (j == 0) ? 0.0 : 1.0 / (Y.width[j] * hlo);
        c[j] = (j == N - 1) ? 0.0 : 1.0 / (Y.width[j] * hhi);
        // mirror wall: u_ghost = -u, so the wall term is -(u - (-u))/(dy*h) = -2u/(dy*h), h = dy
        const double wlo = (j == 0) ? 2.0 : 1.0, whi = (j == N - 1) ? 2.0 : 1.0;
        b[j] = -(wlo / (Y.width[j] * hlo) + whi / (Y.width[j] * hhi));
    }
    for (int j = 1; j < N; ++j) {   // Thomas
        const double m = a[j] / b[j - 1];
        b[j] -= m * c[j - 1];
        r[j] -= m * r[j - 1];
    }
    x[N - 1] = r[N - 1] / b[N - 1];
    for (int j = N - 2; j >= 0; --j) x[j] = (r[j] - c[j] * x[j + 1]) / b[j];
    return x;
}

// Run to steady state from the exact parabola; return max |u - u_steady_discrete|
// (relative) and max |u - exact| (relative).
static void laminarRun(const char* grid, const char* dims, chan::Forcing mode, double& errDisc,
                       double& errExact, double& force, double& forceExpected) {
    chan::Grid g = chan::readGrid(grid, MPI_COMM_WORLD);
    Decomp d = decompFor(g, dims);
    const double nu = 0.5, G = 1.0;                       // exact: u = y (2 - y), bulk 2/3
    const chan::Axis& Y = g.ax[1];
    double dymin = 1e30;
    for (double w : Y.width) dymin = std::min(dymin, w);
    const double dxg = g.ax[0].length / g.ax[0].N, dzg = g.ax[2].length / g.ax[2].N;
    const double lam = 4 * nu * (1 / (dxg * dxg) + 1 / (dymin * dymin) + 1 / (dzg * dzg));
    chan::Params P;
    P.nu = nu;
    P.dt = 0.5 * 2.51 / lam;                               // half the RK3 diffusion limit
    P.forcing = mode;
    P.G = G;
    P.Ubar = 2.0 / 3.0;
    Channel c(d, g, P);
    c.U[0].setInterior([&](int, int j, int) { double y = c.yc(j); return G / (2 * nu) * y * (2 - y); });
    const double tEnd = 15.0;
    while (c.time() < tEnd) c.step();

    std::vector<double> us = steadyProfile(g, nu, G);
    double bulkDisc = 0;
    for (int j = 0; j < Y.N; ++j) bulkDisc += us[j] * Y.width[j];
    bulkDisc /= Y.length;
    // With flow-rate forcing the steady force is the G that gives bulk 2/3.
    const double scale = (mode == chan::Forcing::FlowRate) ? P.Ubar / bulkDisc : 1.0;
    forceExpected = G * scale;
    force = c.force();
    double e1 = 0, e2 = 0;
    for (int k = 0; k < d.n[2]; ++k)
        for (int j = 0; j < d.n[1]; ++j)
            for (int i = 0; i < d.n[0]; ++i) {
                const int gj = d.off[1] + j;
                const double y = c.yc(j);
                e1 = std::max(e1, std::fabs(c.U[0](i, j, k) - scale * us[gj]));
                e2 = std::max(e2, std::fabs(c.U[0](i, j, k) - y * (2 - y)));
            }
    errDisc = gMax(e1, d);
    errExact = gMax(e2, d);
    if (d.rank == 0)
        std::printf("laminar %s: %ld steps, dt %.3g, force %.10f (expected %.10f), err vs discrete %.2e, vs exact %.2e\n",
                    grid, c.steps(), P.dt, force, forceExpected, errDisc, errExact);
}

static void testLaminar(const char* g16, const char* g32, const char* dims) {
    Decomp d0 = decompFor(chan::readGrid(g16, MPI_COMM_WORLD), dims);
    banner(d0, "laminar");
    double eD16, eX16, f16, fe16, eD32, eX32, f32, fe32;
    laminarRun(g16, dims, chan::Forcing::Gradient, eD16, eX16, f16, fe16);
    laminarRun(g32, dims, chan::Forcing::Gradient, eD32, eX32, f32, fe32);
    report(d0, "laminar, fixed gradient: reaches the discrete steady state", eD16 < 1e-9 && eD32 < 1e-9,
           fmt(" (max diff %.2e, %.2e)", eD16, eD32));
    const double order = std::log2(eX16 / eX32);
    report(d0, "laminar: second-order accurate vs the exact parabola", order > 1.8 && order < 2.3,
           fmt(" (error %.2e -> %.2e, order %.2f)", eX16, eX32, order));
    double eDf, eXf, ff, ffe;
    laminarRun(g16, dims, chan::Forcing::FlowRate, eDf, eXf, ff, ffe);
    report(d0, "laminar, fixed flow rate: finds the right pressure gradient",
           std::fabs(ff - ffe) < 1e-8 * ffe && eDf < 1e-9, fmt(" (force %.10f vs %.10f)", ff, ffe));
}

// ---------------------------------------------------------------- inviscid
static void inviscidRun(const char* grid, const char* dims, double dt, double tEnd, double& dE, double& E0,
                        double& dP, double& Pscale, double mgTol) {
    chan::Grid g = chan::readGrid(grid, MPI_COMM_WORLD);
    Decomp d = decompFor(g, dims);
    chan::Params P;
    P.nu = 0.0;
    P.dt = dt;
    P.forcing = chan::Forcing::None;
    // A-071: x-momentum to round-off (1e-12 of sum|u|V) is a property of the FP64 tendencies. With FP32 ones (default since 16 Dec)
    // each increment dt R is rounded to FP32 (6e-8 relative), so the flux sum no longer cancels exactly: 4.6e-12 to 5.8e-11 here
    // (host6 job 018), while the energy check still gives ratio 8.00. FP32 tendencies are tested in `decomp ... tf32` and golden v9.
    P.tendencyFp32 = false;
    if (mgTol >= 0) {
        P.poissonSolver = chan::PoissonSolver::Mg;
        P.mg.tol = mgTol;
    }
    Channel c(d, g, P);
    randomField(c, d, 1.0);
    for (int it = 0; it < (mgTol >= 0 ? 20 : 1); ++it) c.project(1.0);   // an exactly solenoidal start for mg too
    E0 = c.kineticEnergy();
    const double P0 = c.momentumX();
    double s = 0;
    for (int k = 0; k < d.n[2]; ++k)
        for (int j = 0; j < d.n[1]; ++j)
            for (int i = 0; i < d.n[0]; ++i) s += std::fabs(c.U[0](i, j, k)) * c.dy(j) * c.dx() * c.dz();
    Pscale = gSum(s, d);
    c.fillGhosts();   // A-063 (C1): cfl() reads both faces of each cell
    const double cfl0 = c.cfl();
    while (c.time() < tEnd - 1e-12) c.step();
    dE = c.kineticEnergy() - E0;
    dP = c.momentumX() - P0;
    const double dv = c.maxDiv();
    if (d.rank == 0)
        std::printf("inviscid %s: dt %.4g, CFL %.2f, %ld steps, energy change %.3e (relative %.2e), momentum change %.2e, "
                    "max|div| at the end %.2e\n",
                    grid, dt, cfl0, c.steps(), dE, dE / E0, dP, dv);
}

static void testInviscid(const char* grid, const char* dims, double mgTol) {
    Decomp d0 = decompFor(chan::readGrid(grid, MPI_COMM_WORLD), dims);
    banner(d0, mgTol >= 0 ? "inviscid, poisson.solver=mg" : "inviscid");
    double dE1, E0, dP1, Ps, dE2, dP2;
    inviscidRun(grid, dims, 0.004, 0.4, dE1, E0, dP1, Ps, mgTol);
    inviscidRun(grid, dims, 0.002, 0.4, dE2, E0, dP2, Ps, mgTol);
    report(d0, "inviscid: x-momentum conserved to round-off",
           std::fabs(dP1) < 1e-12 * Ps && std::fabs(dP2) < 1e-12 * Ps, fmt(" (%.1e, %.1e of sum|u|V)", dP1 / Ps, dP2 / Ps));
    const double ratio = dE1 / dE2;
    if (mgTol >= 0) {   // a measurement, not a check: what the inexact projection adds to RK3's energy error
        if (d0.rank == 0)
            std::printf("MEASURE inviscid with mg tol %.1e: halving dt: energy error %.2e -> %.2e, ratio %.2f (exact projection: "
                        "ratio 8, RK3 alone)\n", mgTol, dE1 / E0, dE2 / E0, ratio);
        return;
    }
    report(d0, "inviscid: energy error shrinks like dt^3 (RK3), i.e. space conserves energy",
           ratio > 6.0 && ratio < 10.0, fmt(" (halving dt: energy error %.2e -> %.2e, ratio %.2f)", dE1 / E0, dE2 / E0, ratio));
}

// ---------------------------------------------------------------- decomp
static void testDecomp(const char* grid, const char* dims, const char* outdir, const char* label, bool les,
                       const char* lastGuess = nullptr, bool mg = false, bool recip = false, bool precip = false,
                       bool tf32 = false, bool fused = false) {
    chan::Grid g = chan::readGrid(grid, MPI_COMM_WORLD);
    Decomp d = decompFor(g, dims);
    banner(d, lastGuess ? "last" : "decomp");
    chan::Params P;   // channel395 defaults: nu 2e-5, dt 0.2, flow rate 0.1335
    P.les = les;      // M4: with WALE, nu_t must also be layout independent
    P.momentumReciprocal = recip;   // A-049: compared with the default 1-rank run ("1" or "les1"): rounding level, any layout
    P.projectionReciprocal = precip;   // A-050: likewise
    P.tendencyFp32 = tf32;   // A-046: FP32 rounding of each increment dt R (6e-8 relative), so a looser window below
    P.fusedStage = fused;    // A-051: the same expressions in one sweep; the default 1-rank window (1e-10) unless tf32
    if (lastGuess) {  // O-016
        P.pressureStages = chan::PressureStages::Last;
        const std::string gs = lastGuess;
        P.pressureGuess = gs == "zero" ? chan::PressureGuess::Zero
                          : gs == "extrapolated" ? chan::PressureGuess::Extrapolated : chan::PressureGuess::Previous;
        // The extrapolated guess is only conditionally stable: on this mesh it blows up at dt 0.3 (CFL ~0.85) and is stable at
        // dt 0.15 (CFL ~0.45) (O-016, results/o016/stab-*). Its test runs at dt 0.15, so it checks the implementation.
        if (P.pressureGuess == chan::PressureGuess::Extrapolated) P.dt = 0.15;
        if (d.rank == 0) std::printf("time.pressure_stages last, time.pressure_guess %s, dt %.2f\n", lastGuess, P.dt);
    }
    if (mg) {   // A-013: the explicit terms on a grid with x split (FFT needs px = 1); a tight solve, so only the layout differs
        P.poissonSolver = chan::PoissonSolver::Mg;
        P.mg.tol = 1e-12;
        P.mg.maxCycles = 60;
    }
    if (d.rank == 0) std::printf("LES (WALE) %s, poisson.solver %s\n", les ? "on" : "off", mg ? "mg (tol 1e-12)" : "fft");
    Channel c(d, g, P);
    c.U[0].setInterior([&](int i, int j, int k) {
        double y = c.yc(j);
        return 1.5 * P.Ubar * y * (2 - y) + 0.1 * P.Ubar * noise(d.off[0] + i, d.off[1] + j, d.off[2] + k, 0);
    });
    for (int comp = 1; comp < 3; ++comp)
        c.U[comp].setInterior([&](int i, int j, int k) {
            if (comp == 1 && j < c.firstV()) return 0.0;
            return 0.1 * P.Ubar * noise(d.off[0] + i, d.off[1] + j, d.off[2] + k, comp);
        });
    c.project(1.0);
    double divMax = 0, bulkErr = 0, cflMax = 0;
    for (int n = 1; n <= 20; ++n) {
        c.step();
        if (lastGuess) {   // every step must end divergence-free with the bulk velocity held, whatever the guess
            divMax = std::max(divMax, c.maxDiv());
            bulkErr = std::max(bulkErr, std::fabs(c.bulk() - P.Ubar));
            c.fillGhosts();   // A-063 (C1): cfl() reads both faces of each cell
            cflMax = std::max(cflMax, c.cfl());
        }
        if (n % 5 == 0) {
            c.fillGhosts();
            double cfl = c.cfl(), div = c.maxDiv(), b = c.bulk();
            if (d.rank == 0)
                std::printf("step %2ld  t %.1f  CFL %.3f  max|div| %.2e  bulk %.6f  force %.4e\n", c.steps(), c.time(),
                            cfl, div, b, c.force());
        }
    }
    const double divEnd = c.maxDiv();
    report(d, "decomp: still divergence-free after 20 steps", divEnd < (mg ? 1e-9 : 1e-12), fmt(" (%.1e)", divEnd));
    if (lastGuess) {
        report(d, "last: one projection per step", c.timers.projections == 20, fmt(" (%.0f in 20 steps)", double(c.timers.projections)));
        report(d, "last: div U at round-off after every step", divMax < 1e-12, fmt(" (max %.2e)", divMax));
        report(d, "last: bulk velocity held after every step", bulkErr < 1e-13, fmt(" (max error %.2e)", bulkErr));
        // stable: the 'all' run of this test stays at CFL 0.74-0.78 (dt 0.3; ~8 % more with A-063's per-cell Courant number); an
        // instability takes it past 1.5 within 20 steps
        report(d, "last: stable (CFL stays below 1.2)", cflMax < 1.2, fmt(" (max CFL %.3f)", cflMax));
    }
    const std::string mine = std::string(outdir) + "/m3_decomp." + label + ".bin";
    writeFields(mine, {&c.U[0], &c.U[1], &c.U[2], &c.p}, d);
    const std::string refL = lastGuess ? std::string("last-") + lastGuess + "-1" : les ? "les1" : "1";
    const char* refLabel = refL.c_str();
    if (std::strcmp(label, refLabel) != 0 && d.rank == 0) {
        const std::string ref = std::string(outdir) + "/m3_decomp." + refLabel + ".bin";
        FILE *fa = std::fopen(mine.c_str(), "rb"), *fb = std::fopen(ref.c_str(), "rb");
        double maxd = -1, maxv = 0;
        if (fa && fb) {
            std::vector<double> A(4L * d.gn[0] * d.gn[1] * d.gn[2]), B(A.size());
            if (std::fread(A.data(), 8, A.size(), fa) == A.size() && std::fread(B.data(), 8, B.size(), fb) == B.size()) {
                maxd = 0;
                const size_t nU = 3L * d.gn[0] * d.gn[1] * d.gn[2];   // compare velocities
                for (size_t n = 0; n < nU; ++n) {
                    maxd = std::max(maxd, std::fabs(A[n] - B[n]));
                    maxv = std::max(maxv, std::fabs(B[n]));
                }
            }
        }
        if (fa) std::fclose(fa);
        if (fb) std::fclose(fb);
        // mg: measured 5e-15 at max |U| 0.22 on every layout (A-015). tf32 (A-046): below FP32 rounding of the increments
        // accumulated over 20 steps (1e-6), and above layout round-off (1e-12), so the key is shown to act.
        const bool ok = maxd >= 0 && maxd < (tf32 ? 1e-6 : 1e-10) * maxv && (!tf32 || maxd > 1e-12 * maxv);
        std::printf("%s decomp: same velocity as the 1-rank run%s (max diff %.2e, max |U| %.3f)\n", ok ? "PASS" : "FAIL",
                    tf32 ? " within FP32 tendency rounding" : "", maxd, maxv);
        if (!ok) ++nfail;
    }
}

static int run(int argc, char** argv) {
    if (argc < 2) return 2;
    const std::string cmd = argv[1];
    if (cmd == "proj" && argc >= 4) testProj(argv[2], argv[3]);
    else if (cmd == "cfl" && argc >= 4) testCfl(argv[2], argv[3]);   // A-063 (C1)
    else if (cmd == "laminar" && argc >= 5) testLaminar(argv[2], argv[3], argv[4]);
    else if (cmd == "inviscid" && argc >= 4) testInviscid(argv[2], argv[3], argc >= 5 ? std::atof(argv[4]) : -1.0);
    else if (cmd == "decomp" && argc >= 6) {
        bool les = false, mg = false, recip = false, precip = false, tf32 = false, fused = false;
        for (int a = 6; a < argc; ++a) {
            les = les || std::string(argv[a]) == "les";
            mg = mg || std::string(argv[a]) == "mg";
            recip = recip || std::string(argv[a]) == "recip";   // A-049
            precip = precip || std::string(argv[a]) == "precip";   // A-050
            tf32 = tf32 || std::string(argv[a]) == "tf32";   // A-046
            fused = fused || std::string(argv[a]) == "fused";   // A-051
        }
        testDecomp(argv[2], argv[3], argv[4], argv[5], les, nullptr, mg, recip, precip, tf32, fused);
    }
    else if (cmd == "last" && argc >= 7)
        testDecomp(argv[2], argv[3], argv[4], argv[5], false, argv[6]);
    else {
        std::fprintf(stderr, "usage: see the header of tests/test_m3.cpp\n");
        return 2;
    }
    int failed = nfail;
    MPI_Allreduce(MPI_IN_PLACE, &failed, 1, MPI_INT, MPI_MAX, MPI_COMM_WORLD);
    int rank;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    if (rank == 0) std::printf("%s\n", failed ? "FAILED" : "ALL PASS");
    return failed ? 1 : 0;
}

int main(int argc, char** argv) {
    MPI_Init(&argc, &argv);
    int rc = run(argc, argv);
    MPI_Finalize();
    return rc;
}
