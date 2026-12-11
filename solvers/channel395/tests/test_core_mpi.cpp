// Collective behaviour of core: config broadcast, timer reduction, rank-0 logging.
#include "check.hpp"
#include "core/config.hpp"
#include "core/log.hpp"
#include "core/timer.hpp"

#include <cstdio>
#include <filesystem>
#include <fstream>

using namespace ch395::core;

int main(int argc, char** argv) {
    MPI_Init(&argc, &argv);
    int rank = 0, size = 1;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);
    const std::string dir = "test_core_mpi_out";
    if (rank == 0) {
        std::filesystem::create_directories(dir);
        std::ofstream(dir + "/c.ini") << "[grid]\nny = 50\n";
    }
    MPI_Barrier(MPI_COMM_WORLD);
    {   // config: only rank 0 reads the file, all ranks see the value
        Config c;
        c.load(rank == 0 ? dir + "/c.ini" : "ignored-on-other-ranks", MPI_COMM_WORLD);
        CHECK(c.get<int>("grid.ny", 0) == 50);
    }
    {   // timers: rank r makes r+1 calls; totals reduce to min <= mean <= max
        Timers t;
        const int id = t.id("work");
        CHECK(t.id("work") == id);
        for (int k = 0; k <= rank; ++k) {
            auto s = t.scope(id);
            volatile double x = 0;
            for (int i = 0; i < 100000 * (rank + 1); ++i) x = x + 1e-9;
        }
        CHECK(t.stats()[static_cast<size_t>(id)].calls == rank + 1);
        auto red = t.reduce(MPI_COMM_WORLD);
        const auto& r = red.at("work");
        CHECK(r.min <= r.mean + 1e-15 && r.mean <= r.max + 1e-15);
        CHECK(r.min > 0.0);
    }
    {   // mismatched registration is detected on every rank
        Timers t;
        t.id("a");
        if (rank == 1) t.id("only-on-rank-1");
        if (size > 1) CHECK_THROWS(t.reduce(MPI_COMM_WORLD));
    }
    {   // logger: rank 0 writes log.txt
        Logger log;
        log.open(rank, Level::Info, dir, false);
        log.info("hello from %d", rank);
        log.debug("%s", "hidden");
        log.close();
        MPI_Barrier(MPI_COMM_WORLD);
        if (rank == 0) {
            std::ifstream f(dir + "/log.txt");
            std::string s((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
            CHECK(s.find("hello from 0") != std::string::npos);
            CHECK(s.find("hidden") == std::string::npos);
        }
    }
    const int rc = finish("test_core_mpi");
    MPI_Finalize();
    return rc;
}
