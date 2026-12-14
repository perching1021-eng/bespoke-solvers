// ch395: bespoke solver for the channel395 case.
// Phase-1 status: only the core layer exists. Physics modules arrive with T-012..T-016
// (see README.md -> Module map). Modes: "info" (default) and "triad" (memory bandwidth).
#include "core/env.hpp"
#include "core/triad.hpp"

namespace {

void run_info(ch395::core::Env& env) {
    auto& log = env.log;
    const double nu = env.cfg.get<double>("case.nu", 2e-5);
    const double delta = env.cfg.get<double>("case.delta", 1.0);
    const double re_tau = env.cfg.get<double>("case.re_tau_target", 395.0);
    log.info("case: nu=%g delta=%g target Re_tau=%g -> u_tau=%g", nu, delta, re_tau, re_tau * nu / delta);
    log.info("module status: core=ready | grid, field, decomp, ops, poisson, timestep, sgs, forcing, stats, io = "
             "not implemented (T-012..T-016, ADR-0006)");
    env.info["status"] = "skeleton";
}

} // namespace

int main(int argc, char** argv) {
    ch395::core::Env env;
    env.init(argc, argv);
    try {   // A-066 (F3): a malformed config value stops every rank with its message
        if (env.mode == "info") run_info(env);
        else if (env.mode == "triad") ch395::core::run_triad(env);
        else ch395::core::fatal(env, "unknown --mode " + env.mode + " (info|triad)");
    } catch (const std::exception& e) {
        ch395::core::fatal(env, e.what());
    }
    env.finalize();
    return 0;
}
