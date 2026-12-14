#include "core/triad.hpp"

#include <cstdlib>
#include <memory>
#include <omp.h>

namespace ch395::core {

namespace {
struct FreeDeleter {
    void operator()(double* p) const { std::free(p); }
};
using Buf = std::unique_ptr<double, FreeDeleter>;
Buf alloc(size_t n) {
    void* p = nullptr;
    if (posix_memalign(&p, 64, n * sizeof(double)) != 0) return Buf(nullptr);
    return Buf(static_cast<double*>(p));
}
} // namespace

void run_triad(Env& env) {
    const double mb = env.cfg.get<double>("triad.array_mb", 128.0);
    const int repeats = env.cfg.get<int>("triad.repeats", 20);
    // A-066 (F3): an array of 0 doubles (array_mb <= 0, or below 8 bytes) would be read out of bounds; no repeat gives no time
    if (!(mb > 0) || static_cast<size_t>(mb * 1024.0 * 1024.0 / sizeof(double)) < 1)
        fatal(env, "triad.array_mb: expected a value > 0 that holds at least one double");
    if (repeats < 1) fatal(env, "triad.repeats: expected >= 1");
    const size_t n = static_cast<size_t>(mb * 1024.0 * 1024.0 / sizeof(double));
    Buf A = alloc(n), B = alloc(n), C = alloc(n);
    if (!A || !B || !C) fatal(env, "triad: allocation failed (reduce triad.array_mb)");
    double* __restrict a = A.get();
    double* __restrict b = B.get();
    double* __restrict c = C.get();

#pragma omp parallel for schedule(static) // first touch in the same pattern as the kernel
    for (size_t i = 0; i < n; ++i) {
        a[i] = 0.0;
        b[i] = 1.0;
        c[i] = 2.0;
    }
    const int t_triad = env.timers.id("triad");
    const double s = 3.0;
    double best = 1e300;
    for (int r = 0; r < repeats; ++r) {
        MPI_Barrier(env.comm);
        const double t0 = MPI_Wtime();
        env.timers.start(t_triad);
#pragma omp parallel for simd schedule(static)
        for (size_t i = 0; i < n; ++i) a[i] = b[i] + s * c[i];
        env.timers.stop(t_triad);
        MPI_Barrier(env.comm);
        const double dt = MPI_Wtime() - t0;
        if (r > 0 && dt < best) best = dt; // skip the first (warm-up) repeat
    }
    if (repeats < 2) best = 1e300;
    double check = a[n / 2], total = 0.0;
    MPI_Allreduce(&check, &total, 1, MPI_DOUBLE, MPI_SUM, env.comm);
    if (total != 7.0 * env.size) fatal(env, "triad: wrong result");

    const double bytes = 3.0 * sizeof(double) * static_cast<double>(n) * env.size; // STREAM convention
    const double gbs = bytes / best / 1e9;
    env.metrics["triad_best_s"] = best;
    env.metrics["triad_bytes_total"] = bytes;
    env.metrics["triad_GBps_total"] = gbs;
    env.metrics["triad_GBps_per_rank"] = gbs / env.size;
    env.metrics["steps"] = repeats;
    env.metrics["time_per_step_s"] = best;
    env.log.info("triad: %.1f MB/array/rank, best %.4f s -> %.2f GB/s total (%.2f GB/s per rank, %d threads/rank)",
                 mb, best, gbs, gbs / env.size, env.threads);
}

} // namespace ch395::core
