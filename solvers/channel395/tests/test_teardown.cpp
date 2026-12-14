// A-061 (A3): ~PoissonFFT and ~PoissonMG free no communicator while an exception unwinds on the rank, and none after MPI_Finalize.
// MPI_Comm_free is collective: a rank that throws alone would wait in it for ranks that never come, instead of reaching main's
// handler (which aborts every rank); after MPI_Finalize no MPI call is allowed. Decomp got the same guards in A-056.
// MPI_Comm_free is interposed here (PMPI) to count the calls. Run on 2 ranks, where the multigrid agglomerates a level (3 cells
// in z per rank do not divide by the factor 2), so both solvers own communicators.
//   mpirun -n 2 ./test_teardown
#include <cstdio>
#include <stdexcept>
#include <vector>
#include "../src/core/decomp.hpp"
#include "../src/core/poisson_fft.hpp"
#include "../src/core/poisson_mg.hpp"

static int frees = 0;
extern "C" int MPI_Comm_free(MPI_Comm* c) {
    ++frees;
    return PMPI_Comm_free(c);
}

int main(int argc, char** argv) {
    MPI_Init(&argc, &argv);
    int rank = 0, size = 1;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);
    int fails = 0;
    auto report = [&](const char* name, bool ok, int got) {
        std::printf("rank %d: %s %s (MPI_Comm_free calls: %d)\n", rank, ok ? "PASS" : "FAIL", name, got);
        if (!ok) ++fails;
    };
    {
        const core::Decomp d = core::makeDecomp(MPI_COMM_WORLD, {8, 4, 3 * size}, {true, false, true}, {1, 1, size});
        const std::vector<double> a{0.0, 1.0, 1.0, 1.0}, c{1.0, 1.0, 1.0, 0.0}, b{-1.0, -2.0, -2.0, -1.0};
        const core::MgOptions o;
        // 1. Normal destruction frees the solvers' communicators (the counter sees them; the multigrid agglomerates on > 1 rank).
        int f0 = 0, agg = 0;   // counted from after the constructors (PoissonMG frees a temporary communicator while it builds)
        {
            core::PoissonFFT f(d, 1.0, 1.0, a, b, c);
            core::PoissonMG m(d, 1.0, 1.0, a, b, c, o);
            agg = m.aggSteps();
            f0 = frees;
        }
        const int normal = frees - f0;
        report("normal destruction frees the solvers' communicators", normal >= 2 && (size == 1 || rank != 0 || agg > 0), normal);
        // 2. While an exception unwinds: none.
        try {
            core::PoissonFFT f(d, 1.0, 1.0, a, b, c);
            core::PoissonMG m(d, 1.0, 1.0, a, b, c, o);
            f0 = frees;
            throw std::runtime_error("test");
        } catch (const std::runtime_error&) {
        }
        report("no MPI_Comm_free while an exception unwinds", frees == f0, frees - f0);
        // 3. After MPI_Finalize: none (before the fix ~PoissonFFT called MPI_Comm_free there, which MPI does not allow).
        auto* fh = new core::PoissonFFT(d, 1.0, 1.0, a, b, c);
        auto* mh = new core::PoissonMG(d, 1.0, 1.0, a, b, c, o);
        std::fflush(stdout);
        MPI_Barrier(MPI_COMM_WORLD);
        MPI_Finalize();
        f0 = frees;
        delete mh;
        delete fh;
        report("no MPI_Comm_free after MPI_Finalize", frees == f0, frees - f0);
    }   // d: Decomp's own guard (A-056)
    return fails ? 1 : 0;
}
