#pragma once
// Dependency-free test macros. Each test executable returns non-zero on any failure (on any rank).
#include <cmath>
#include <cstdio>
#include <mpi.h>

inline int g_failures = 0;

#define CHECK(cond)                                                                                \
    do {                                                                                           \
        if (!(cond)) {                                                                             \
            std::fprintf(stderr, "%s:%d CHECK failed: %s\n", __FILE__, __LINE__, #cond);           \
            ++g_failures;                                                                          \
        }                                                                                          \
    } while (0)

#define CHECK_NEAR(a, b, tol)                                                                      \
    do {                                                                                           \
        const double _a = (a), _b = (b);                                                           \
        if (!(std::fabs(_a - _b) <= (tol))) {                                                      \
            std::fprintf(stderr, "%s:%d CHECK_NEAR failed: %s=%g vs %s=%g (tol %g)\n", __FILE__,   \
                         __LINE__, #a, _a, #b, _b, static_cast<double>(tol));                      \
            ++g_failures;                                                                          \
        }                                                                                          \
    } while (0)

#define CHECK_THROWS(expr)                                                                         \
    do {                                                                                           \
        bool _t = false;                                                                           \
        try {                                                                                      \
            expr;                                                                                  \
        } catch (...) {                                                                            \
            _t = true;                                                                             \
        }                                                                                          \
        if (!_t) {                                                                                 \
            std::fprintf(stderr, "%s:%d expected exception: %s\n", __FILE__, __LINE__, #expr);     \
            ++g_failures;                                                                          \
        }                                                                                          \
    } while (0)

// Collective: combine failures over ranks, print a summary on rank 0, return the exit code.
inline int finish(const char* name) {
    int total = 0, rank = 0;
    MPI_Allreduce(&g_failures, &total, 1, MPI_INT, MPI_SUM, MPI_COMM_WORLD);
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    if (rank == 0) std::printf("%s: %s (%d failures)\n", name, total ? "FAILED" : "passed", total);
    return total ? 1 : 0;
}
