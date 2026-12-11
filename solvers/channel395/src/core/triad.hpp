#pragma once
// STREAM-triad memory-bandwidth benchmark (MPI + OpenMP): a[i] = b[i] + s*c[i].
// Used for machine characterisation (T-008) and as the smoke test of the bench harness.
#include "core/env.hpp"

namespace ch395::core {
void run_triad(Env& env);
}
