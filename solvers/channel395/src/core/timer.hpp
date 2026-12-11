#pragma once
// Phase timers. Register names once (outside the time loop) to get an integer id; start/stop by id,
// so nothing allocates in the hot path. Standard phase names: docs/performance-methodology.md section 7.
//
//   const int t_poisson = timers.id("poisson");
//   { auto s = timers.scope(t_poisson); solve(...); }
//
// reduce() is collective: every rank must have registered the same names in the same order.
#include <map>
#include <mpi.h>
#include <string>
#include <vector>

namespace ch395::core {

class Timers {
  public:
    struct Stat {
        double total = 0.0;
        long calls = 0;
        double started = -1.0;
    };
    struct Reduced {
        double min = 0, mean = 0, max = 0;
        long calls = 0;
    };

    int id(const std::string& name);
    void start(int id) { stats_[static_cast<size_t>(id)].started = MPI_Wtime(); }
    void stop(int id) {
        Stat& s = stats_[static_cast<size_t>(id)];
        s.total += MPI_Wtime() - s.started;
        s.calls += 1;
        s.started = -1.0;
    }
    class Scope {
      public:
        Scope(Timers& t, int id) : t_(t), id_(id) { t_.start(id_); }
        ~Scope() { t_.stop(id_); }
        Scope(const Scope&) = delete;
        Scope& operator=(const Scope&) = delete;

      private:
        Timers& t_;
        int id_;
    };
    Scope scope(int id) { return Scope(*this, id); }
    // Add time measured elsewhere (e.g. a module's own counters), as if start/stop had run `calls` times.
    void add(int id, double seconds, long calls) {
        Stat& s = stats_[static_cast<size_t>(id)];
        s.total += seconds;
        s.calls += calls;
    }

    void reset();
    const std::vector<std::string>& names() const { return names_; }
    const std::vector<Stat>& stats() const { return stats_; }
    // Collective. Throws if ranks registered different numbers of timers.
    std::map<std::string, Reduced> reduce(MPI_Comm comm) const;

  private:
    std::vector<std::string> names_;
    std::vector<Stat> stats_;
};

} // namespace ch395::core
