// External review ITEM 3 probe (untimed): does the FP32 multigrid (poisson.mg_precision=mixed) lose the x-z shift on coarse levels at
// the weak problem's coarse spacing? Relative residual ||r - L phi||_2 / ||r||_2 (FP64 residual) after c = 1..C cycles from a zero
// guess, V(2,1), FP64 and mixed, for one grid (the emulated weak problem at p: 8 x 8 boxes stretched to Lx = 8 sqrt(p), Lz = 4 sqrt(p)).
// rhs = L(noise), compatible by construction (as test_mg). The levels (describe()) are printed; the per-level min |diag / b_j| and the
// rows whose FP32 b_j + diag equals FP32 b_j (the review's mechanism) come from the desk script shift_loss.py.
//   mpirun -n 4 ./probe_mg_fp32 grid.dat 2,1,2 10
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include "case/grid.hpp"
#include "case/pressure.hpp"
#include "core/comm.hpp"
#include "core/poisson_mg.hpp"

using namespace core;

static double noise(int gi, int gj, int gk) {   // test_mg's: deterministic, the same on any rank count
    uint64_t h = uint64_t(gi) * 0x9E3779B97F4A7C15ull ^ uint64_t(gj) * 0xC2B2AE3D27D4EB4Full ^
                 uint64_t(gk) * 0x165667B19E3779F9ull;
    h ^= h >> 33; h *= 0xFF51AFD7ED558CCDull; h ^= h >> 33;
    return double(h >> 11) / double(1ull << 53) * 2.0 - 1.0;
}

static int run(int argc, char** argv) {
    if (argc < 4) {
        std::fprintf(stderr, "usage: probe_mg_fp32 grid.dat px,1,pz cycles\n");
        return 2;
    }
    std::array<int, 3> dreq{1, 1, 0};
    std::sscanf(argv[2], "%d,%d,%d", &dreq[0], &dreq[1], &dreq[2]);
    const int C = std::atoi(argv[3]);
    chan::Grid g = chan::readGrid(argv[1], MPI_COMM_WORLD);
    Decomp d = makeDecomp(MPI_COMM_WORLD, chan::sizes(g), {true, false, true}, dreq);
    std::vector<double> a, b, c;
    chan::pressureCoeffsY(g.ax[1], a, b, c);
    const double dx = chan::uniformSpacing(g.ax[0], d), dz = chan::uniformSpacing(g.ax[2], d);
    Field pt(d.n), r(d.n);
    pt.setInterior([&](int i, int j, int k) { return noise(d.off[0] + i, d.off[1] + j, d.off[2] + k); });
    exchange({&pt}, d);
    chan::applyPressureLaplacian(pt, r, g, d);
    if (d.rank == 0) {
        std::printf("grid %dx%dx%d, Lx %.6g, Lz %.6g, dx %.6g, dz %.6g, ranks %d (%d x %d x %d)\n", d.gn[0], d.gn[1], d.gn[2],
                    g.ax[0].length, g.ax[2].length, dx, dz, d.size, d.dims[0], d.dims[1], d.dims[2]);
    }
    for (int mixed = 0; mixed < 2; ++mixed) {
        double prev = 1.0;
        for (int cyc = 1; cyc <= C; ++cyc) {
            MgOptions o;
            o.tol = 1e-300;   // a residual after every cycle; runs exactly maxCycles
            o.maxCycles = cyc;
            o.warm = false;
            o.mixed = mixed == 1;
            PoissonMG mg(d, dx, dz, a, b, c, o);
            Field phi(d.n);
            mg.solve(r, phi);
            const double res = mg.lastResidual();
            if (d.rank == 0) {
                if (cyc == 1) std::printf("%s levels: %s\n", mixed ? "mixed" : "FP64", mg.describe().c_str());
                std::printf("%s cycles %2d relres %.4e factor %.4f%s\n", mixed ? "mixed" : "FP64 ", cyc, res, res / prev,
                            std::isfinite(res) ? "" : " NOT FINITE");
            }
            prev = res;
        }
    }
    return 0;
}

int main(int argc, char** argv) {
    MPI_Init(&argc, &argv);
    const int rc = run(argc, argv);
    MPI_Finalize();
    return rc;
}
