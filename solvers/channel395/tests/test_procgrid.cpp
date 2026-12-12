// Unit tests of the process-grid chooser (core/procgrid.hpp, A-003). Serial; no MPI communication.
#include "check.hpp"
#include "core/procgrid.hpp"

using namespace core;

int main(int argc, char** argv) {
    MPI_Init(&argc, &argv);
    // Validity: the Poisson solver's three layouts need py <= min(Ny, Nz) and pz <= min(Nx, Nz).
    CHECK(gridValid(60, 76, 90, 76, 60));   // the largest valid grid on 60x76x90
    CHECK(!gridValid(60, 76, 90, 76, 90));  // pz = 90 > Nx = 60
    CHECK(!gridValid(60, 76, 90, 77, 1));   // py > Ny
    CHECK(!gridValid(60, 76, 90, 1, 61));   // pz > Nx (Z layout splits x by pz)
    CHECK(!gridValid(200, 76, 40, 50, 1));  // py > Nz (Y layout splits z by py)

    // One rank: the only grid, no communication.
    auto r1 = rankGrids(1, 40, 50, 60);
    CHECK(r1.size() == 1 && r1[0].py == 1 && r1[0].pz == 1 && r1[0].total() == 0.0);

    // Sorted cheapest first, every entry valid and a factorisation of np.
    auto r = rankGrids(64, 160, 50, 240);
    CHECK(!r.empty());
    for (size_t i = 0; i < r.size(); ++i) {
        CHECK(r[i].py * r[i].pz == 64);
        CHECK(gridValid(160, 50, 240, r[i].py, r[i].pz));
        if (i) CHECK(r[i - 1].total() <= r[i].total());
    }

    // The case that motivates A-003 (T-019): 10^4 ranks on the x16 domain of the 60x76x90 mesh (240 x 76 x 360). MPI's most
    // square grid is 100 x 100, invalid because py = 100 > Ny = 76. The chooser returns a valid grid.
    CHECK(!gridValid(240, 76, 360, 100, 100));
    auto big = rankGrids(10000, 240, 76, 360);
    CHECK(!big.empty());
    CHECK(big[0].py <= 76 && big[0].pz <= 240 && big[0].py * big[0].pz == 10000);

    // No valid grid: more ranks than py * pz can hold.
    CHECK(rankGrids(50 * 41, 40, 50, 60).empty());   // pz would need >= 41 > min(Nx, Nz) = 40

    // The model: more latency per message favours fewer partners; the latency term scales with alpha.
    GridModel m;
    const GridCost a = gridCost(160, 50, 240, 8, 8, m);
    m.alpha *= 2;
    const GridCost b = gridCost(160, 50, 240, 8, 8, m);
    CHECK_NEAR(b.latency, 2 * a.latency, 1e-15);
    CHECK_NEAR(b.bandwidth, a.bandwidth, 1e-15);
    // Halo and all-to-all bytes per rank of a y-slab (pz = 1) have no z part.
    const GridCost slab = gridCost(40, 50, 30, 4, 1, GridModel{});
    CHECK(slab.latency > 0 && slab.bandwidth > 0);

    if (g_failures == 0) std::printf("test_procgrid: all checks passed\n");
    MPI_Finalize();
    return g_failures ? 1 : 0;
}
