// Milestone 1 tests: decomposition, halo exchange, parallel I/O, grid.
// Run on several rank counts (tests/run_tests.sh); every check must pass on all.
//
//   mpirun -n 4 ./build/test_m1 case/grid.dat build/out [dims, e.g. 2,1,2]
#include <cmath>
#include <cstdio>
#include <string>
#include "../src/case/grid.hpp"
#include "../src/core/comm.hpp"
#include "../src/core/fieldio.hpp"

using namespace core;

static int nfail = 0;
static void report(const Decomp& d, const char* name, long bad) {
    bad = long(gSum(double(bad), d));
    if (d.rank == 0) std::printf("%s %s%s\n", bad ? "FAIL" : "PASS", name,
                                 bad ? (" (" + std::to_string(bad) + " bad values)").c_str() : "");
    if (bad) ++nfail;
}

// A value that identifies a global cell uniquely and exactly (integers in a double).
static double tag(int gi, int gj, int gk) { return gi + 100.0 * gj + 10000.0 * gk; }

int main(int argc, char** argv) {
    MPI_Init(&argc, &argv);
    if (argc < 3) {
        std::fprintf(stderr, "usage: test_m1 grid.dat outdir [dx,dy,dz]\n");
        MPI_Abort(MPI_COMM_WORLD, 2);
    }
    std::array<int, 3> dreq{0, 0, 0};
    if (argc > 3) std::sscanf(argv[3], "%d,%d,%d", &dreq[0], &dreq[1], &dreq[2]);

    const std::array<int, 3> gn{40, 50, 30};
    Decomp d = makeDecomp(MPI_COMM_WORLD, gn, {true, false, true}, dreq);
    if (d.rank == 0)
        std::printf("ranks %d, process grid %d x %d x %d\n", d.size, d.dims[0], d.dims[1], d.dims[2]);

    // 1. Every global cell is owned by exactly one rank.
    {
        long bad = 0;
        for (int a = 0; a < 3; ++a)
            if (d.off[a] < 0 || d.off[a] + d.n[a] > gn[a] || d.n[a] < 1) ++bad;
        double total = gSum(double(d.nLocal()), d);
        if (d.rank == 0 && total != 40.0 * 50 * 30) ++bad;
        report(d, "decomposition covers 60000 cells", bad);
    }

    // 1b. A-056: a Decomp owns its Cartesian communicator. Copies share it, and it is freed (MPI_Comm_free) with the last copy, not
    //     before. An attribute's delete callback counts the frees: MPI calls it when the communicator is freed.
    {
        static int freed = 0;
        int key = MPI_KEYVAL_INVALID;
        MPI_Comm_create_keyval(MPI_COMM_NULL_COPY_FN,
                               [](MPI_Comm, int, void*, void*) -> int { ++freed; return MPI_SUCCESS; }, &key, nullptr);
        long bad = 0;
        for (int rep = 0; rep < 3; ++rep) {
            freed = 0;
            Decomp* a = new Decomp(makeDecomp(MPI_COMM_WORLD, gn, {true, false, true}, dreq));
            MPI_Comm_set_attr(a->comm, key, nullptr);
            Decomp b = *a;                     // a copy shares the communicator
            delete a;
            if (freed != 0) ++bad;             // not freed while b holds it
            MPI_Barrier(b.comm);               // and still usable through the copy
            { Decomp c = std::move(b); }       // the last holder goes
            if (freed != 1) ++bad;             // freed exactly once
        }
        MPI_Comm_free_keyval(&key);
        report(d, "Decomp frees its communicator with the last copy (A-056)", bad);
    }

    auto wrap = [&](int a, int g) { return d.periodic[a] ? (g + gn[a]) % gn[a] : g; };
    auto fill = [&](Field& f, double shift) {
        std::fill(f.v.begin(), f.v.end(), -1.0);   // sentinel in every ghost
        f.setInterior([&](int i, int j, int k) {
            return shift + tag(d.off[0] + i, d.off[1] + j, d.off[2] + k);
        });
    };
    // Check all ghost cells of f: face ghosts must hold the neighbour's value
    // (wrapped in x and z), wall ghosts and edge/corner ghosts must be untouched.
    auto checkGhosts = [&](const Field& f, double shift) {
        long bad = 0;
        const auto& n = d.n;
        for (int k = -1; k <= n[2]; ++k)
            for (int j = -1; j <= n[1]; ++j)
                for (int i = -1; i <= n[0]; ++i) {
                    int outside = (i < 0 || i >= n[0]) + (j < 0 || j >= n[1]) + (k < 0 || k >= n[2]);
                    if (outside == 0) continue;           // interior
                    double expect = -1.0;
                    bool wallGhost = (j < 0 && d.atBoundary(1, 0)) || (j >= n[1] && d.atBoundary(1, 1));
                    if (outside == 1 && !wallGhost)
                        expect = shift + tag(wrap(0, d.off[0] + i), d.off[1] + j, wrap(2, d.off[2] + k));
                    if (f(i, j, k) != expect) ++bad;
                }
        return bad;
    };

    // 2. Scalar halo exchange.
    {
        Field p(d.n);
        fill(p, 0.0);
        exchange({&p}, d);
        report(d, "halo exchange, scalar field", checkGhosts(p, 0.0));
    }

    // 3. Vector halo exchange (3 components in one message per neighbour).
    VecField U(d.n);
    {
        for (int c = 0; c < 3; ++c) fill(U[c], 1e6 * (c + 1));
        exchange(U, d);
        long bad = 0;
        for (int c = 0; c < 3; ++c) bad += checkGhosts(U[c], 1e6 * (c + 1));
        report(d, "halo exchange, vector field", bad);
    }

    // 4. Parallel I/O: round trip, and the global layout of the file.
    {
        Field p(d.n);
        fill(p, 0.0);
        const std::string path = std::string(argv[2]) + "/m1_io.bin";
        writeFields(path, {&p, &U[0], &U[1], &U[2]}, d);

        Field p2(d.n);
        VecField U2(d.n);
        readFields(path, {&p2, &U2[0], &U2[1], &U2[2]}, d);
        long bad = 0;
        for (int k = 0; k < d.n[2]; ++k)
            for (int j = 0; j < d.n[1]; ++j)
                for (int i = 0; i < d.n[0]; ++i) {
                    if (p2(i, j, k) != p(i, j, k)) ++bad;
                    for (int c = 0; c < 3; ++c)
                        if (U2[c](i, j, k) != U[c](i, j, k)) ++bad;
                }
        report(d, "parallel I/O round trip", bad);

        bad = 0;   // rank 0 reads the raw file serially: value at (block, k, j, i) must be its tag
        if (d.rank == 0) {
            FILE* fp = std::fopen(path.c_str(), "rb");
            const long nc = 40L * 50 * 30;
            std::vector<double> all(4 * nc);
            if (!fp || std::fread(all.data(), sizeof(double), all.size(), fp) != all.size()) bad = 1;
            if (fp) std::fclose(fp);
            for (int b = 0; b < 4 && !bad; ++b)
                for (long c = 0; c < nc; ++c) {
                    int gi = c % 40, gj = (c / 40) % 50, gk = c / 2000;
                    if (all[b * nc + c] != 1e6 * b + tag(gi, gj, gk)) ++bad;
                }
        }
        report(d, "file layout is global (x fastest), independent of ranks", bad);
    }

    // 5. Grid geometry.
    {
        chan::Grid g = chan::readGrid(argv[1], d);
        double vol = 0;
        for (int k = 0; k < d.n[2]; ++k)
            for (int j = 0; j < d.n[1]; ++j)
                for (int i = 0; i < d.n[0]; ++i)
                    vol += g.V(d.off[0] + i, d.off[1] + j, d.off[2] + k);
        vol = gSum(vol, d);
        // 60000 terms summed in a rank-dependent order: roundoff ~1e-12 (measured)
        report(d, "total volume = 4 x 2 x 2", std::fabs(vol - 16.0) > 1e-10);

        long bad = 0;
        for (int a = 0; a < 3; ++a)
            for (int f = 0; f <= g.ax[a].N; ++f)
                if (!(g.ax[a].w[f] > 0 && g.ax[a].w[f] <= 1 && g.ax[a].delta[f] > 0)) ++bad;
        const chan::Axis& y = g.ax[1];
        if (std::fabs(y.w[25] - 0.5) > 1e-5) ++bad;                       // mid-plane: symmetric cells
        if (std::fabs(y.delta[0] - 2.0 / y.width[0]) > 1e-9 * y.delta[0]) ++bad;  // wall: half a cell
        // Mirror symmetry in y holds only to the 6-digit rounding of the nodes:
        // values in [1,2) are written as 1.xxxxx, i.e. to +-5e-6 (measured max 5.0e-6).
        for (int f = 0; f <= 50; ++f)
            if (std::fabs(y.node[f] + y.node[50 - f] - 2.0) > 5.1e-6) ++bad;
        if (std::fabs(g.ax[0].w[0] - 0.5) > 1e-12 || std::fabs(g.ax[0].delta[0] - 10.0) > 1e-9) ++bad;
        report(d, "grid weights and delta coefficients", bad);
        if (d.rank == 0)
            std::printf("grid: wall dy = %.6g, centre dy = %.6g, ratio %.6g\n", y.width[0], y.width[24],
                        y.width[24] / y.width[0]);
    }

    if (d.rank == 0)
        std::printf("comm on rank 0: %ld halo calls, %ld messages, %ld bytes, %ld allreduces\n",
                    stats.haloCalls, stats.haloMsgs, stats.haloBytes, stats.allreduces);
    if (d.rank == 0) std::printf("%s\n", nfail ? "FAILED" : "ALL PASS");
    MPI_Finalize();
    return nfail ? 1 : 0;
}
