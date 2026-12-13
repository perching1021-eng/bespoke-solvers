// Unit tests of the process-grid chooser (core/procgrid.hpp, A-003; the multigrid grid, A-015). Serial; no MPI communication.
#include <cmath>
#include <utility>
#include <vector>
#include "check.hpp"
#include "core/poisson_mg.hpp"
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

    // Multigrid grids px x 1 x pz (A-015): valid when Nx % px == 0 and Nz % pz == 0; on the alpha/beta model.
    CHECK(PoissonMG::levelCount(60, 90, 3.0, 1.0, MgOptions{}) == 5);   // 60x90 > 60x45 > 30x15 > 15x5 > 5x5 (dx = 3 dz)
    CHECK(PoissonMG::levelCount(40, 30, 1.0, 1.0, MgOptions{}) == 4);   // 40x30 > 20x15 > 10x5 > 5x5
    CHECK(PoissonMG::levelCount(7, 1, 1.0, 1.0, MgOptions{}) == 1);     // nothing to coarsen
    // spanRatio (a019): agglomeration puts levels on fewer ranks. 60x90 (dx = 3 dz): on 1 x 1 x 2 the first coarsening (z by 2)
    // does not divide 45, so every level below the finest runs on one rank; 2 x 1 x 1 keeps them split; 1 x 1 x 5 is perfect.
    auto span = [](int Nx, int Nz, int px, int pz) { return PoissonMG::spanRatio(Nx, Nz, 3.0, 1.0, px, pz, MgOptions{}); };
    CHECK(std::fabs(span(60, 90, 1, 2) - 1.3757) < 1e-3);
    CHECK(std::fabs(span(60, 90, 2, 1) - 1.0116) < 1e-3);
    CHECK(std::fabs(span(60, 90, 2, 2) - 1.3988) < 1e-3);
    CHECK(std::fabs(span(60, 90, 4, 1) - 1.0867) < 1e-3);
    CHECK(span(60, 90, 1, 5) == 1.0 && span(60, 90, 1, 1) == 1.0);
    CHECK(std::fabs(span(120, 180, 1, 4) - 1.5764) < 1e-3 && std::fabs(span(120, 180, 4, 1) - 1.0210) < 1e-3);
    CHECK(span(60, 90, 1, 4) == 0.0);   // 90 % 4 != 0
    const auto mg4 = rankMgGrids(4, 60, 76, 90);   // 4x1x1 and 2x1x2 (1x1x4: 90 % 4 != 0)
    CHECK(mg4.size() == 2);
    CHECK(mg4.size() == 2 && mg4[0].px == 2 && mg4[0].pz == 2);   // the default network: the bytes decide (fewest halo cells)
    GridModel msgOnly;
    msgOnly.beta = 0;
    const auto mm = rankMgGrids(4, 60, 76, 90, MgHaloPlan{}, msgOnly);
    CHECK(mm.size() == 2 && mm[0].px == 4 && mm[0].pz == 1);   // messages only: one split direction (2 neighbours, not 4)
    CHECK(rankMgGrids(1, 60, 76, 90).size() == 1 && rankMgGrids(1, 60, 76, 90)[0].total() == 0.0);   // one rank: no halo
    CHECK(rankMgGrids(7, 60, 76, 90).empty());   // 7 divides neither 60 nor 90
    {   // more multigrid exchanges cost more latency, and the latency scales with alpha
        MgHaloPlan h2;
        h2.exchanges *= 2;
        const GridCost c1 = mgGridCost(240, 76, 360, 8, 8), c2 = mgGridCost(240, 76, 360, 8, 8, h2);
        CHECK(c2.latency > c1.latency && c2.bandwidth > c1.bandwidth);
        GridModel a2;
        a2.alpha *= 2;
        CHECK_NEAR(mgGridCost(240, 76, 360, 8, 8, MgHaloPlan{}, a2).latency, 2 * c1.latency, 1e-15);
    }
    {   // A-028: run.dims auto (mg) takes the least modelled compute (cells x span x (1 + rowCells / nx)) + halo (pickMgGrid)
        auto pickOn = [&](int np, int Nx, int Nz, const MgComputeModel& c) {
            const auto rk = rankMgGrids(np, Nx, 76, Nz);
            std::vector<double> sp(rk.size());
            for (size_t q = 0; q < rk.size(); ++q) sp[q] = span(Nx, Nz, rk[q].px, rk[q].pz);
            const size_t k = pickMgGrid(rk, sp, Nx, 76, Nz, c);
            return k < rk.size() ? std::make_pair(rk[k].px, rk[k].pz) : std::make_pair(0, 0);
        };
        const MgComputeModel def;
        CHECK(pickOn(4, 60, 90, def) == std::make_pair(2, 2));     // a027: 2x1x2 3 % faster than 4x1x1 (span 1.40 vs 1.09)
        CHECK(pickOn(4, 120, 180, def) == std::make_pair(2, 2));   // a027: 10 % faster than 4x1x1; 1x1x4 (span 1.58) never
        // Stock np 2 (2x1x1 vs 1x1x2) and x16 np 4 (2x1x2 vs 1x1x4) are within 0.5 % on the default model: not pinned here.
        CHECK(pickOn(2, 120, 180, def) == std::make_pair(1, 2));   // x4 and x16 np 2: halo + compute favour 1x1x2 by 8-9 %
        CHECK(pickOn(2, 240, 360, def) == std::make_pair(1, 2));
        CHECK(pickOn(5, 60, 90, def) == std::make_pair(1, 5));     // np 5: 1x1x5 (x rows of 60, span 1.00) over 5x1x1 (rows of 12)
        MgComputeModel noRow;
        noRow.rowCells = 0;   // without the row term the lower span wins (the old filter's choice at stock np 4)
        CHECK(pickOn(4, 60, 90, noRow) == std::make_pair(4, 1));
        CHECK_NEAR(mgComputeSeconds(60, 76, 90, 4, 1, 1.0), 2.5e-7 * 102600 * (1 + 14.0 / 15), 1e-12);
        CHECK_NEAR(mgComputeSeconds(60, 76, 90, 2, 2, 2.0), 2 * mgComputeSeconds(60, 76, 90, 2, 2, 1.0), 1e-15);
        const auto r4 = rankMgGrids(4, 60, 76, 90);
        CHECK(pickMgGrid(r4, std::vector<double>(r4.size(), 0.0), 60, 76, 90) == r4.size());   // no valid span: none
    }

    if (g_failures == 0) std::printf("test_procgrid: all checks passed\n");
    MPI_Finalize();
    return g_failures ? 1 : 0;
}
