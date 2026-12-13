// Milestone 4 tests: the WALE eddy viscosity (notes/08 §7).
//
//   test_m4 wale <grid> <dims>
//     1. Linear velocity u_b = sum_a A_ab x_a (the same gradient A everywhere):
//        the discrete gradient is exact, so nu_t must equal the textbook WALE
//        formula evaluated with A, in every cell (relative error < 1e-12).
//        Checks the gradient stencils, their orientation and OpenFOAM's
//        k-form of the model against the textbook form.
//     2. Plane shear u(y) (the laminar profile): WALE's defining property is
//        nu_t = 0 for pure shear; checked exactly, wall rows included.
//     3. The wall value of nu (ghost/first-cell average) is the molecular nu.
//
//   test_m4 amd <grid> <dims>   (A-048, sgs.model=amd)
//     1. Linear velocity with gradient A, then -A: nu_t = the textbook AMD formula (Rozema et al. 2015) with the
//        local cell sizes (dx, dy(j), dz), in every cell where it is positive (relative error < 1e-12), and exactly
//        0 where the formula is negative (the clip); A gives positive cells, -A negative ones on the test meshes.
//     2. Plane shear (the laminar profile): nu_t = 0 exactly.
#include <cmath>
#include <cstdio>
#include <string>
#include "../src/case/channel.hpp"
#include "../src/core/comm.hpp"

using chan::Channel;
using core::Decomp;
using core::gMax;
using core::gSum;

static int nfail = 0;
static void report(const Decomp& d, const char* name, bool ok, double val) {
    ok = gSum(ok ? 0.0 : 1.0, d) == 0.0;
    if (d.rank == 0) std::printf("%s %s (%.3e)\n", ok ? "PASS" : "FAIL", name, val);
    if (!ok) ++nfail;
}

// Textbook WALE (Nicoud & Ducros 1999) with g_ab = d u_b / d x_a.
static double waleTextbook(const double g[3][3], double D, double Cw) {
    double g2[3][3], S2 = 0, Sd2 = 0;
    for (int a = 0; a < 3; ++a)
        for (int b = 0; b < 3; ++b) {
            g2[a][b] = 0;
            for (int c = 0; c < 3; ++c) g2[a][b] += g[a][c] * g[c][b];
            S2 += 0.25 * (g[a][b] + g[b][a]) * (g[a][b] + g[b][a]);
        }
    const double tr = (g2[0][0] + g2[1][1] + g2[2][2]) / 3;
    for (int a = 0; a < 3; ++a)
        for (int b = 0; b < 3; ++b) {
            const double sd = 0.5 * (g2[a][b] + g2[b][a]) - (a == b ? tr : 0);
            Sd2 += sd * sd;
        }
    return (Cw * D) * (Cw * D) * std::pow(Sd2, 1.5) / (std::pow(S2, 2.5) + std::pow(Sd2, 1.25));
}

// Textbook AMD (Rozema et al. 2015) before the clip, g_ab = d u_b / d x_a, filter widths D2 = (dx^2, dy^2, dz^2).
static double amdTextbook(const double g[3][3], const double D2[3], double C) {
    double num = 0, den = 0;
    for (int c = 0; c < 3; ++c)
        for (int a = 0; a < 3; ++a)
            for (int b = 0; b < 3; ++b) num -= D2[c] * g[c][a] * g[c][b] * 0.5 * (g[a][b] + g[b][a]);
    for (int a = 0; a < 3; ++a)
        for (int b = 0; b < 3; ++b) den += g[a][b] * g[a][b];
    return C * num / den;
}

static void testAmd(const char* grid, const char* dims) {
    chan::Grid g = chan::readGrid(grid, MPI_COMM_WORLD);
    std::array<int, 3> dr{1, 0, 0};
    std::sscanf(dims, "%d,%d,%d", &dr[0], &dr[1], &dr[2]);
    Decomp d = core::makeDecomp(MPI_COMM_WORLD, chan::sizes(g), {true, false, true}, dr);
    if (d.rank == 0)
        std::printf("amd: ranks %d, process grid %d x %d x %d, mesh %d x %d x %d\n", d.size, d.dims[0], d.dims[1],
                    d.dims[2], d.gn[0], d.gn[1], d.gn[2]);
    chan::Params P;
    P.les = true;
    P.amd = true;
    Channel c(d, g, P);
    const chan::Axis& Y = g.ax[1];
    const double dx = c.dx(), dz = c.dz();
    for (double sign : {1.0, -1.0}) {
        double A[3][3] = {{0.3, -0.7, 0.2}, {1.1, -0.1, 0.5}, {-0.4, 0.9, -0.2}};
        for (auto& r : A)
            for (double& x : r) x *= sign;
        auto lin = [&](int b, double x, double y, double z) { return A[0][b] * x + A[1][b] * y + A[2][b] * z; };
        for (int k = -1; k <= d.n[2]; ++k)
            for (int j = -1; j <= d.n[1]; ++j)
                for (int i = -1; i <= d.n[0]; ++i) {
                    const double xf = (d.off[0] + i) * dx, xc = xf + 0.5 * dx;
                    const double zf = (d.off[2] + k) * dz, zc = zf + 0.5 * dz;
                    const int gj = d.off[1] + j;
                    const double yc = c.yc(j);
                    const double yf = (gj >= 0 && gj <= Y.N) ? Y.node[gj] : yc;
                    c.U[0](i, j, k) = lin(0, xf, yc, zc);
                    c.U[1](i, j, k) = lin(1, xc, yf, zc);
                    c.U[2](i, j, k) = lin(2, xc, yc, zf);
                }
        c.updateNut();
        double maxRel = 0, maxClip = 0, npos = 0, nneg = 0;
        for (int k = 0; k < d.n[2]; ++k)
            for (int j = 0; j < d.n[1]; ++j) {
                const double D2[3] = {dx * dx, c.dy(j) * c.dy(j), dz * dz};
                const double ref = amdTextbook(A, D2, P.Camd);
                for (int i = 0; i < d.n[0]; ++i) {
                    const double nut = c.nu(i, j, k) - P.nu;
                    if (ref > 0) maxRel = std::max(maxRel, std::fabs(nut - ref) / ref), npos += 1;
                    else maxClip = std::max(maxClip, std::fabs(c.nu(i, j, k) - P.nu)), nneg += 1;
                }
            }
        maxRel = gMax(maxRel, d), maxClip = gMax(maxClip, d), npos = gSum(npos, d), nneg = gSum(nneg, d);
        if (d.rank == 0) std::printf("amd: gradient %+gA: %g cells with a positive formula, %g clipped\n", sign, npos, nneg);
        report(d, sign > 0 ? "amd: linear field A, nu_t = textbook AMD where positive (max rel. error)"
                           : "amd: linear field -A, nu_t = textbook AMD where positive (max rel. error)",
               maxRel < 1e-12, maxRel);
        report(d, sign > 0 ? "amd: linear field A, nu_t = 0 exactly where the formula is negative (max |nu_t|)"
                           : "amd: linear field -A, nu_t = 0 exactly where the formula is negative (max |nu_t|)",
               maxClip == 0.0, maxClip);
        report(d, sign > 0 ? "amd: linear field A has positive cells" : "amd: linear field -A has clipped cells",
               sign > 0 ? npos > 0 : nneg > 0, sign > 0 ? npos : nneg);
    }
    for (int comp = 0; comp < 3; ++comp)
        c.U[comp].setInterior([&](int, int j, int) {
            const double y = c.yc(j);
            return comp == 0 ? 1.5 * P.Ubar * y * (2 - y) : 0.0;
        });
    c.fillGhosts();
    c.updateNut();
    double maxNut = 0;
    for (int k = 0; k < d.n[2]; ++k)
        for (int j = 0; j < d.n[1]; ++j)
            for (int i = 0; i < d.n[0]; ++i) maxNut = std::max(maxNut, std::fabs(c.nu(i, j, k) - P.nu));
    maxNut = gMax(maxNut, d);
    report(d, "amd: plane shear gives nu_t = 0 exactly (max |nu_t|)", maxNut == 0.0, maxNut);
}

static void testWale(const char* grid, const char* dims) {
    chan::Grid g = chan::readGrid(grid, MPI_COMM_WORLD);
    std::array<int, 3> dr{1, 0, 0};
    std::sscanf(dims, "%d,%d,%d", &dr[0], &dr[1], &dr[2]);
    Decomp d = core::makeDecomp(MPI_COMM_WORLD, chan::sizes(g), {true, false, true}, dr);
    if (d.rank == 0)
        std::printf("wale: ranks %d, process grid %d x %d x %d, mesh %d x %d x %d\n", d.size, d.dims[0], d.dims[1],
                    d.dims[2], d.gn[0], d.gn[1], d.gn[2]);
    chan::Params P;
    P.les = true;
    Channel c(d, g, P);
    const chan::Axis& Y = g.ax[1];
    const double dx = c.dx(), dz = c.dz();

    // 1. Linear field, set on every point including ghosts (no wall conditions:
    //    the field is not a channel flow, it only exercises the stencils).
    const double A[3][3] = {{0.3, -0.7, 0.2}, {1.1, -0.1, 0.5}, {-0.4, 0.9, -0.2}};
    auto lin = [&](int b, double x, double y, double z) { return A[0][b] * x + A[1][b] * y + A[2][b] * z; };
    for (int k = -1; k <= d.n[2]; ++k)
        for (int j = -1; j <= d.n[1]; ++j)
            for (int i = -1; i <= d.n[0]; ++i) {
                const double xf = (d.off[0] + i) * dx, xc = xf + 0.5 * dx;
                const double zf = (d.off[2] + k) * dz, zc = zf + 0.5 * dz;
                const int gj = d.off[1] + j;
                const double yc = c.yc(j);
                const double yf = (gj >= 0 && gj <= Y.N) ? Y.node[gj] : yc;   // v outside the walls is never used
                c.U[0](i, j, k) = lin(0, xf, yc, zc);
                c.U[1](i, j, k) = lin(1, xc, yf, zc);
                c.U[2](i, j, k) = lin(2, xc, yc, zf);
            }
    c.updateNut();
    double maxRel = 0;
    for (int k = 0; k < d.n[2]; ++k)
        for (int j = 0; j < d.n[1]; ++j) {
            const double D = std::cbrt(dx * c.dy(j) * dz);
            const double ref = waleTextbook(A, D, P.Cw);
            for (int i = 0; i < d.n[0]; ++i)
                maxRel = std::max(maxRel, std::fabs(c.nu(i, j, k) - P.nu - ref) / ref);
        }
    maxRel = gMax(maxRel, d);
    report(d, "wale: linear field, nu_t = textbook WALE in every cell (max rel. error)", maxRel < 1e-12, maxRel);

    // 2. Plane shear: the laminar profile, through the real wall conditions.
    for (int comp = 0; comp < 3; ++comp)
        c.U[comp].setInterior([&](int, int j, int) {
            const double y = c.yc(j);
            return comp == 0 ? 1.5 * P.Ubar * y * (2 - y) : 0.0;
        });
    c.fillGhosts();
    c.updateNut();
    double maxNut = 0;
    for (int k = 0; k < d.n[2]; ++k)
        for (int j = 0; j < d.n[1]; ++j)
            for (int i = 0; i < d.n[0]; ++i) maxNut = std::max(maxNut, std::fabs(c.nu(i, j, k) - P.nu));
    maxNut = gMax(maxNut, d);
    report(d, "wale: plane shear gives nu_t = 0 exactly (max |nu_t|)", maxNut == 0.0, maxNut);

    // 3. Wall value of nu after nuGhosts, with nu_t > 0 in the first cells.
    c.nu.setInterior([&](int i, int j, int k) { return P.nu * (2 + std::sin(i + 2.0 * j + 3.0 * k)); });
    c.nuGhosts();
    double maxWall = 0;
    const int n1 = d.n[1];
    for (int k = 0; k < d.n[2]; ++k)
        for (int i = 0; i < d.n[0]; ++i) {
            if (d.atBoundary(1, 0)) maxWall = std::max(maxWall, std::fabs(0.5 * (c.nu(i, -1, k) + c.nu(i, 0, k)) - P.nu));
            if (d.atBoundary(1, 1))
                maxWall = std::max(maxWall, std::fabs(0.5 * (c.nu(i, n1, k) + c.nu(i, n1 - 1, k)) - P.nu));
        }
    maxWall = gMax(maxWall, d);
    report(d, "wale: nu on the wall = molecular nu (max diff)", maxWall < 1e-18, maxWall);
}

static int run(int argc, char** argv) {
    if (argc >= 4 && std::string(argv[1]) == "wale") testWale(argv[2], argv[3]);
    else if (argc >= 4 && std::string(argv[1]) == "amd") testAmd(argv[2], argv[3]);
    else {
        std::fprintf(stderr, "usage: see the header of tests/test_m4.cpp\n");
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
    const int rc = run(argc, argv);
    MPI_Finalize();
    return rc;
}
