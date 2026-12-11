#pragma once
// Writes <out>/run.json (rank 0 only): provenance + effective config + reduced timers + results.
// The bench harness (bench/run_scaling.py --parser runjson) reads this file.
#include "core/env.hpp"

namespace ch395::core {
void write_run_json(const Env& env, const std::map<std::string, Timers::Reduced>& timers, double wall_s);
std::string json_escape(const std::string& s);
} // namespace ch395::core
