#include "core/env.hpp"

#include "core/report.hpp"

#include <cstdio>
#include <cstring>
#include <filesystem>
#include <omp.h>
#include <stdexcept>
#include <vector>

namespace ch395::core {

void fatal(const Env& env, const std::string& msg) {
    std::fprintf(stderr, "[r%d FATAL] %s\n", env.rank, msg.c_str());
    std::fflush(stderr);
    MPI_Abort(env.comm, 1);
    std::abort();
}

static void usage(const char* prog, const std::map<std::string, std::string>& aliases) {
    std::printf("usage: %s [-c config.ini] [--set section.key=value]... [--out DIR] [--mode NAME]\n", prog);
    for (const auto& [flag, target] : aliases)
        std::printf("  %-8s %s\n", flag.c_str(),
                    target.rfind("--", 0) == 0 ? target.c_str() : ("VALUE = --set " + target + "=VALUE").c_str());
}

void Env::init(int argc, char** argv, const std::map<std::string, std::string>& aliases) {
    MPI_Init_thread(&argc, &argv, MPI_THREAD_FUNNELED, &thread_level);
    MPI_Comm_rank(comm, &rank);
    MPI_Comm_size(comm, &size);
    const int ompThreads = omp_get_max_threads();
    threads = threaded ? ompThreads : 1;   // A-066 (F4)
    t_start = MPI_Wtime();

    std::vector<std::string> sets;
    for (int i = 1; i < argc; ++i) {
        std::string a = argv[i];
        if (auto al = aliases.find(a); al != aliases.end()) {
            if (al->second.rfind("--", 0) == 0) a = al->second;
            else {
                if (i + 1 >= argc) fatal(*this, "missing value after " + a);
                sets.push_back(al->second + "=" + argv[++i]);
                continue;
            }
        }
        auto next = [&](const char* what) -> std::string {
            if (i + 1 >= argc) fatal(*this, std::string("missing value after ") + what);
            return argv[++i];
        };
        if (a == "-c" || a == "--config") config_path = next("-c");
        else if (a == "--set") sets.push_back(next("--set"));
        else if (a == "--out") out_dir = next("--out");
        else if (a == "--mode") mode = next("--mode");
        else if (a == "-h" || a == "--help") {
            if (rank == 0) usage(argv[0], aliases);
            MPI_Finalize();
            std::exit(0);
        } else fatal(*this, "unknown argument: " + a);
    }
    try {
        cfg.load(config_path, comm);
        for (const auto& s : sets) cfg.set(s);
    } catch (const std::exception& e) {
        fatal(*this, e.what());
    }
    if (rank == 0) {   // A-056: a failure on rank 0 aborts every rank with the message (the others would wait in the barrier)
        try {
            std::filesystem::create_directories(out_dir);
        } catch (const std::exception& e) {
            fatal(*this, "cannot create the output directory '" + out_dir + "': " + e.what());
        }
    }
    MPI_Barrier(comm);
    std::string level;
    bool allRanks = false;
    try {   // A-066 (F3): a malformed value stops every rank with its message, as in main's handler (A-056)
        level = cfg.get<std::string>("run.log_level", "info");
        allRanks = cfg.get<bool>("run.log_all_ranks", false);
    } catch (const std::exception& e) {
        fatal(*this, e.what());
    }
    log.open(rank, parse_level(level), out_dir, allRanks);
    if (!threaded && ompThreads > 1)   // A-066 (F4)
        log.warn("OMP_NUM_THREADS=%d is ignored: %s is not threaded (one thread per MPI rank)", ompThreads, mode.c_str());
    if (thread_level < MPI_THREAD_FUNNELED)
        log.warn("MPI provides thread level %d < MPI_THREAD_FUNNELED", thread_level);
    log.info("ch395 starting: mode=%s ranks=%d threads/rank=%d config=%s out=%s", mode.c_str(), size,
             threads, config_path.empty() ? "(none)" : config_path.c_str(), out_dir.c_str());
}

void Env::finalize() {
    const double wall = MPI_Wtime() - t_start;
    std::map<std::string, Timers::Reduced> red;
    try {
        red = timers.reduce(comm);
    } catch (const std::exception& e) {
        log.error("%s", e.what());
    }
    if (rank == 0) write_run_json(*this, red, wall);
    log.info("done in %.3f s; wrote %s/run.json", wall, out_dir.c_str());
    log.close();
    MPI_Finalize();
}

} // namespace ch395::core
