#include "core/report.hpp"

#include "build_info.hpp"

#include <cmath>
#include <ctime>
#include <fstream>
#include <unistd.h>

namespace ch395::core {

std::string json_escape(const std::string& s) {
    std::string o;
    for (char c : s) {
        switch (c) {
        case '"': o += "\\\""; break;
        case '\\': o += "\\\\"; break;
        case '\n': o += "\\n"; break;
        case '\t': o += "\\t"; break;
        default:
            if (static_cast<unsigned char>(c) < 0x20) o += ' ';
            else o += c;
        }
    }
    return o;
}

static std::string num(double v) {
    if (!std::isfinite(v)) return "null";
    char b[64];
    std::snprintf(b, sizeof b, "%.9g", v);
    return b;
}

void write_run_json(const Env& env, const std::map<std::string, Timers::Reduced>& timers, double wall_s) {
    char host[256] = "?";
    gethostname(host, sizeof host - 1);
    char lib[MPI_MAX_LIBRARY_VERSION_STRING] = "?";
    int len = 0;
    MPI_Get_library_version(lib, &len);
    std::string libs(lib, static_cast<size_t>(len));
    libs = libs.substr(0, libs.find('\n'));
    std::time_t now = std::time(nullptr);
    char ts[32];
    std::strftime(ts, sizeof ts, "%Y-%m-%dT%H:%M:%SZ", std::gmtime(&now));

    std::ofstream f(env.out_dir + "/run.json");
    f << "{\n  \"schema\": 1,\n  \"solver\": \"ch395\",\n  \"mode\": \"" << json_escape(env.mode) << "\",\n";
    f << "  \"finished_utc\": \"" << ts << "\",\n  \"hostname\": \"" << json_escape(host) << "\",\n";
    f << "  \"git\": \"" << build::git << "\",\n";
    f << "  \"build\": {\"type\": \"" << build::build_type << "\", \"compiler\": \"" << json_escape(build::compiler)
      << "\", \"flags\": \"" << json_escape(build::flags) << "\"},\n";
    f << "  \"mpi\": {\"ranks\": " << env.size << ", \"thread_level\": " << env.thread_level
      << ", \"library\": \"" << json_escape(libs) << "\"},\n";
    f << "  \"omp_threads\": " << env.threads << ",\n  \"wall_s\": " << num(wall_s) << ",\n";
    f << "  \"config\": {";
    bool first = true;
    for (const auto& [k, v] : env.cfg.used()) {
        f << (first ? "\n" : ",\n") << "    \"" << json_escape(k) << "\": \"" << json_escape(v) << "\"";
        first = false;
    }
    f << "\n  },\n  \"timers\": {";
    first = true;
    for (const auto& [k, r] : timers) {
        f << (first ? "\n" : ",\n") << "    \"" << json_escape(k) << "\": {\"min\": " << num(r.min)
          << ", \"mean\": " << num(r.mean) << ", \"max\": " << num(r.max) << ", \"calls\": " << r.calls << "}";
        first = false;
    }
    f << "\n  },\n  \"results\": {";
    first = true;
    for (const auto& [k, v] : env.metrics) {
        f << (first ? "\n" : ",\n") << "    \"" << json_escape(k) << "\": " << num(v);
        first = false;
    }
    for (const auto& [k, v] : env.info) {
        f << (first ? "\n" : ",\n") << "    \"" << json_escape(k) << "\": \"" << json_escape(v) << "\"";
        first = false;
    }
    f << "\n  }\n}\n";
}

} // namespace ch395::core
