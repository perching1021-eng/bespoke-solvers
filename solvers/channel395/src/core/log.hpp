#pragma once
// Minimal printf-style logger. By default only rank 0 prints (to stdout and <out>/log.txt).
// Lines look like:  [   12.345s r0 INFO ] message
#include <cstdarg>
#include <cstdio>
#include <string>

#if defined(__GNUC__)
#define CH395_PRINTF(f, a) __attribute__((format(printf, f, a)))
#else
#define CH395_PRINTF(f, a)
#endif

namespace ch395::core {

enum class Level { Debug = 0, Info = 1, Warn = 2, Error = 3 };
Level parse_level(const std::string& s);

class Logger {
  public:
    Logger() = default;
    ~Logger();
    Logger(const Logger&) = delete;
    Logger& operator=(const Logger&) = delete;
    // all_ranks: every rank logs (to log.rank<N>.txt); otherwise only rank 0.
    void open(int rank, Level level, const std::string& out_dir, bool all_ranks);
    void close();

    // printf-style; the format attribute makes the compiler check every call site.
    void log(Level lvl, const char* fmt, ...) CH395_PRINTF(3, 4);
    void debug(const char* fmt, ...) CH395_PRINTF(2, 3);
    void info(const char* fmt, ...) CH395_PRINTF(2, 3);
    void warn(const char* fmt, ...) CH395_PRINTF(2, 3);
    void error(const char* fmt, ...) CH395_PRINTF(2, 3);
    void vlog(Level lvl, const char* fmt, std::va_list ap);

  private:
    int rank_ = 0;
    bool active_ = false;
    Level level_ = Level::Info;
    std::FILE* file_ = nullptr;
    double t0_ = 0.0;
};

} // namespace ch395::core
