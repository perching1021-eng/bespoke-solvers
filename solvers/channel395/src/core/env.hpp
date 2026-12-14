#pragma once
// Run environment: MPI + OpenMP init, command line, config, logger, timers, results, run.json.
// One Env per process; pass it by reference to modules (no globals).
//
// Command line:  ch395 [-c config.ini] [--set section.key=value]... [--out DIR] [--mode NAME]
// A program may also accept short aliases, e.g. {"-dt", "time.dt"}: "-dt 0.1" means "--set time.dt=0.1".
// An alias whose target starts with "--" stands for that option, e.g. {"-out", "--out"}.
#include "core/config.hpp"
#include "core/log.hpp"
#include "core/timer.hpp"

#include <map>
#include <mpi.h>
#include <string>

namespace ch395::core {

struct Env {
    MPI_Comm comm = MPI_COMM_WORLD;
    int rank = 0, size = 1, threads = 1, thread_level = 0;
    // A-066 (F4): false for a program with no threaded code (channel395): threads (run.json omp_threads, the start-up log) is then 1
    // whatever OMP_NUM_THREADS says, and a larger OMP_NUM_THREADS is reported as ignored. Set before init().
    bool threaded = true;
    std::string mode = "info", out_dir = ".", config_path;
    Config cfg;
    Logger log;
    Timers timers;
    // Anything a run wants in run.json under "results" (e.g. steps, time_per_step_s, cells).
    std::map<std::string, double> metrics;
    std::map<std::string, std::string> info;

    // Collective. Later options win; --set and aliases override the config file.
    void init(int argc, char** argv, const std::map<std::string, std::string>& aliases = {});
    void finalize();                  // collective: writes <out>/run.json, MPI_Finalize
    double t_start = 0.0;
};

[[noreturn]] void fatal(const Env& env, const std::string& msg);

} // namespace ch395::core
