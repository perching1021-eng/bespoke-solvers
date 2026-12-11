#include "core/timer.hpp"

#include <stdexcept>

namespace ch395::core {

int Timers::id(const std::string& name) {
    for (size_t i = 0; i < names_.size(); ++i)
        if (names_[i] == name) return static_cast<int>(i);
    names_.push_back(name);
    stats_.emplace_back();
    return static_cast<int>(names_.size() - 1);
}

void Timers::reset() {
    for (auto& s : stats_) s = Stat{};
}

std::map<std::string, Timers::Reduced> Timers::reduce(MPI_Comm comm) const {
    int n = static_cast<int>(names_.size()), nmin = 0, nmax = 0, size = 1;
    MPI_Comm_size(comm, &size);
    MPI_Allreduce(&n, &nmin, 1, MPI_INT, MPI_MIN, comm);
    MPI_Allreduce(&n, &nmax, 1, MPI_INT, MPI_MAX, comm);
    if (nmin != nmax) throw std::runtime_error("Timers::reduce: ranks registered different timers");
    std::vector<double> tot(static_cast<size_t>(n)), mn(tot.size()), mx(tot.size()), sum(tot.size());
    for (int i = 0; i < n; ++i) tot[static_cast<size_t>(i)] = stats_[static_cast<size_t>(i)].total;
    if (n > 0) {
        MPI_Allreduce(tot.data(), mn.data(), n, MPI_DOUBLE, MPI_MIN, comm);
        MPI_Allreduce(tot.data(), mx.data(), n, MPI_DOUBLE, MPI_MAX, comm);
        MPI_Allreduce(tot.data(), sum.data(), n, MPI_DOUBLE, MPI_SUM, comm);
    }
    std::map<std::string, Reduced> out;
    for (size_t i = 0; i < static_cast<size_t>(n); ++i)
        out[names_[i]] = Reduced{mn[i], sum[i] / size, mx[i], stats_[i].calls};
    return out;
}

} // namespace ch395::core
