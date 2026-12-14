// Unit tests of the process-grid chooser (core/procgrid.hpp, A-003; the multigrid grid, A-015). Serial; no MPI communication.
#include <array>
#include <cmath>
#include <utility>
#include <vector>
#include "check.hpp"
#include "core/decomp.hpp"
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
    {   // A-028: run.dims auto (mg) takes the least modelled compute (cells x ((1 - f) + f span) x (1 + rowCells / nx)) + halo
        auto pickOn = [&](int np, int Nx, int Nz, const MgComputeModel& c, const GridModel& net) {
            const auto rk = rankMgGrids(np, Nx, 76, Nz, MgHaloPlan{}, net);
            std::vector<double> sp(rk.size());
            for (size_t q = 0; q < rk.size(); ++q) sp[q] = span(Nx, Nz, rk[q].px, rk[q].pz);
            const size_t k = pickMgGrid(rk, sp, Nx, 76, Nz, c);
            return k < rk.size() ? std::make_pair(rk[k].px, rk[k].pz) : std::make_pair(0, 0);
        };
        const MgComputeModel def;
        const GridModel target;   // the default (cluster) network: halo bytes weigh as much as the compute at these block sizes
        GridModel node;           // one node, shared-memory halo: 20x the bandwidth
        node.beta = target.beta / 20;
        // Only picks with a modelled margin >= 2.5 % are pinned (the model's error on the measured pairs is 2.9 % rms).
        // Stock and x4 at np 4: 2x1x2 on either network (a027: 3 % and 10 % faster than 4x1x1; a028: x4 1x1x4, span 1.58, 17 % slower).
        CHECK(pickOn(4, 60, 90, def, target) == std::make_pair(2, 2));
        CHECK(pickOn(4, 60, 90, def, node) == std::make_pair(2, 2));
        CHECK(pickOn(4, 120, 180, def, target) == std::make_pair(2, 2));
        CHECK(pickOn(4, 120, 180, def, node) == std::make_pair(2, 2));
        CHECK(pickOn(2, 60, 90, def, node) == std::make_pair(2, 1));     // a028 np 2: 2x1x1 1 % faster on one node (1x1x2 span 1.38)
        CHECK(pickOn(2, 60, 90, def, target) == std::make_pair(1, 2));   //   the target network: 1x1x2's fewer halo bytes win
        CHECK(pickOn(2, 120, 180, def, target) == std::make_pair(1, 2));
        CHECK(pickOn(2, 240, 360, def, target) == std::make_pair(1, 2));   // a028 np 2: 1x1x2 0.9 % faster on one node
        CHECK(pickOn(5, 60, 90, def, target) == std::make_pair(1, 5));     // np 5: 1x1x5 (x rows of 60, span 1.00) over 5x1x1
        // Not pinned: x16 np 4 (2x1x2 by 1.9 % on one node, measured 3.5 % faster than 1x1x4; 1x1x4 by 2.6 % on the target network).
        MgComputeModel noRow;
        noRow.rowCells = 0;   // without the row term the lower span wins on one node (the old filter's choice at stock np 4)
        CHECK(pickOn(4, 60, 90, noRow, node) == std::make_pair(4, 1));
        CHECK_NEAR(mgComputeSeconds(60, 76, 90, 4, 1, 1.0), 2.5e-7 * 102600 * (1 + 8.0 / 15), 1e-12);
        CHECK_NEAR(mgComputeSeconds(60, 76, 90, 2, 2, 2.0), 1.49 * mgComputeSeconds(60, 76, 90, 2, 2, 1.0), 1e-12);   // f = 0.49
        const auto r4 = rankMgGrids(4, 60, 76, 90);
        CHECK(pickMgGrid(r4, std::vector<double>(r4.size(), 0.0), 60, 76, 90) == r4.size());   // no valid span: none
    }

    {   // A-028 at the target (orch, 02:34Z): on the strong (fixed 7680x76x11520, 6.7e9 cells) and weak (1.64M cells per rank) meshes of
        // the sized layout study (o017-layout-projection-v5), the default model picks blocks with long x rows (x length >= 0.75 of
        // the square block's side) and span <= 1.10 (the A-022 warning threshold) at every rank count from 1e3 to 1e6.
        struct Case { int Nx, Nz, np; };
        const Case cases[] = {{7680, 11520, 900},    {7680, 11520, 2700},   {7680, 11520, 10800},    {7680, 11520, 21600},
                              {7680, 11520, 86400},  {7680, 11520, 345600}, {7680, 11520, 1382400},  {3840, 5760, 1024},
                              {6480, 9720, 2916},    {11520, 17280, 8100},  {23040, 34560, 24300},   {37500, 56250, 78125},
                              {75000, 112500, 390625}, {135000, 202500, 1171875}};
        for (const Case& t : cases) {
            const auto rk = rankMgGrids(t.np, t.Nx, 76, t.Nz);
            std::vector<double> sp(rk.size());
            for (size_t q = 0; q < rk.size(); ++q) sp[q] = span(t.Nx, t.Nz, rk[q].px, rk[q].pz);
            const size_t k = pickMgGrid(rk, sp, t.Nx, 76, t.Nz);
            const bool ok = k < rk.size() && sp[k] <= 1.10 &&
                            double(t.Nx) / rk[k].px >= 0.75 * std::sqrt(double(t.Nx) * t.Nz / t.np);
            if (!ok) std::printf("  target pick %d x 76 x %d on %d ranks: grid %d x 1 x %d, span %.3f\n", t.Nx, t.Nz, t.np,
                                 k < rk.size() ? rk[k].px : 0, k < rk.size() ? rk[k].pz : 0, k < rk.size() ? sp[k] : 0.0);
            CHECK(ok);
        }
    }

    // A-038: node-aware placement (core/decomp.hpp), pure functions. Off-node neighbour messages per exchange against the card's
    // formula: a b_x x b_z node block sends 2 b_x + 2 b_z of its 4 b_x b_z messages off-node; MPI's default order (row-major, z
    // fastest) with p_z >= n makes a node a 1 x n strip in z: 2 n + 2 of 4 n.
    {
        const std::array<bool, 3> per = {true, false, true};
        auto offFrac = [&](std::array<int, 3> gd, std::array<int, 3> gb, int nodeSize, bool useBlocks) {
            const int nr = gd[0] * gd[1] * gd[2];
            std::vector<int> nodeOf(static_cast<size_t>(nr));
            for (int q = 0; q < nr; ++q) nodeOf[size_t(q)] = q / nodeSize;   // default: Cartesian rank = world rank, nodes consecutive
            if (useBlocks)
                for (int nd = 0; nd < nr / nodeSize; ++nd)
                    for (int lr = 0; lr < nodeSize; ++lr) nodeOf[size_t(nodeBlockRank(gd, gb, nd, lr))] = nd;
            long all = 0;
            const long cut = offNodeMessages(gd, per, nodeOf.data(), &all);
            return double(cut) / double(all);
        };
        // 48 ranks per node on a 24 x 1 x 96 grid (48 nodes): the best block is 6 x 8 (or 8 x 6, the same cost), 28 / 192 off-node
        std::array<int, 3> blk{};
        CHECK(chooseNodeBlock({24, 1, 96}, per, 48, blk));
        CHECK(blk[1] == 1 && blk[0] * blk[2] == 48 && (blk[0] == 6 || blk[0] == 8));
        CHECK_NEAR(offFrac({24, 1, 96}, blk, 48, true), 28.0 / 192, 1e-15);
        CHECK_NEAR(offFrac({24, 1, 96}, blk, 48, false), 98.0 / 192, 1e-15);   // the default: -71 % with blocks (A-037 v9b)
        // a direction that fits on the node whole sends nothing off-node across it: 8 x 1 x 96 with 48 per node -> 8 x 6, 16 / 192
        CHECK(chooseNodeBlock({8, 1, 96}, per, 48, blk));
        CHECK(blk[0] == 8 && blk[2] == 6);
        CHECK_NEAR(offFrac({8, 1, 96}, blk, 48, true), 16.0 / 192, 1e-15);
        // the desktop check: 8 ranks as 2 virtual nodes of 4 on 2 x 1 x 4 -> 2 x 2 blocks, 8 of 32 off-node; default 1 x 4: 16 of 32
        CHECK(chooseNodeBlock({2, 1, 4}, per, 4, blk));
        CHECK(blk[0] == 2 && blk[2] == 2);
        CHECK_NEAR(offFrac({2, 1, 4}, blk, 4, true), 8.0 / 32, 1e-15);
        CHECK_NEAR(offFrac({2, 1, 4}, blk, 4, false), 16.0 / 32, 1e-15);
        // the mapping is a bijection, and node 0's local rank 0 is Cartesian rank 0 (world rank 0 keeps rank 0)
        {
            std::vector<int> seen(24 * 96, 0);
            CHECK(chooseNodeBlock({24, 1, 96}, per, 48, blk));
            for (int nd = 0; nd < 48; ++nd)
                for (int lr = 0; lr < 48; ++lr) ++seen[size_t(nodeBlockRank({24, 1, 96}, blk, nd, lr))];
            bool once = true;
            for (int hits : seen) once = once && hits == 1;
            CHECK(once);
            CHECK(nodeBlockRank({24, 1, 96}, blk, 0, 0) == 0);
        }
        // no tiling block: 6 ranks per node on 4 x 1 x 4
        CHECK(!chooseNodeBlock({4, 1, 4}, per, 6, blk));
    }

    if (g_failures == 0) std::printf("test_procgrid: all checks passed\n");
    MPI_Finalize();
    return g_failures ? 1 : 0;
}
