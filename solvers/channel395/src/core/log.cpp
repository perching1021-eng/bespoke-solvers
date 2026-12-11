#include "core/log.hpp"

#include <cstdarg>
#include <mpi.h>

namespace ch395::core {

Level parse_level(const std::string& s) {
    if (s == "debug") return Level::Debug;
    if (s == "warn") return Level::Warn;
    if (s == "error") return Level::Error;
    return Level::Info;
}

Logger::~Logger() { close(); }

void Logger::open(int rank, Level level, const std::string& out_dir, bool all_ranks) {
    rank_ = rank;
    level_ = level;
    active_ = all_ranks || rank == 0;
    t0_ = MPI_Wtime();
    if (!active_) return;
    const std::string name = all_ranks ? "log.rank" + std::to_string(rank) + ".txt" : "log.txt";
    file_ = std::fopen((out_dir + "/" + name).c_str(), "w");
}

void Logger::close() {
    if (file_) std::fclose(file_);
    file_ = nullptr;
}

#define CH395_FORWARD(LVL)                                                                         \
    va_list ap;                                                                                    \
    va_start(ap, fmt);                                                                             \
    vlog(LVL, fmt, ap);                                                                            \
    va_end(ap)

void Logger::log(Level lvl, const char* fmt, ...) { CH395_FORWARD(lvl); }
void Logger::debug(const char* fmt, ...) { CH395_FORWARD(Level::Debug); }
void Logger::info(const char* fmt, ...) { CH395_FORWARD(Level::Info); }
void Logger::warn(const char* fmt, ...) { CH395_FORWARD(Level::Warn); }
void Logger::error(const char* fmt, ...) { CH395_FORWARD(Level::Error); }

void Logger::vlog(Level lvl, const char* fmt, std::va_list ap) {
    if (!active_ || static_cast<int>(lvl) < static_cast<int>(level_)) return;
    static const char* names[] = {"DEBUG", "INFO ", "WARN ", "ERROR"};
    char msg[2048];
    std::vsnprintf(msg, sizeof msg, fmt, ap);
    char line[2200];
    std::snprintf(line, sizeof line, "[%10.3fs r%d %s] %s\n", MPI_Wtime() - t0_, rank_,
                  names[static_cast<int>(lvl)], msg);
    std::fputs(line, lvl >= Level::Warn ? stderr : stdout);
    if (file_) {
        std::fputs(line, file_);
        std::fflush(file_);
    }
}

} // namespace ch395::core
