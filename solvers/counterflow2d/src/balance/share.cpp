#include "balance/share.hpp"

#include <algorithm>
#include <numeric>

namespace cf2d::balance {

Share::Share(MPI_Comm comm) : comm_(comm) {
  MPI_Comm_rank(comm, &rank_);
  MPI_Comm_size(comm, &ranks_);
  load_.resize(ranks_);
}

int Share::plan(const std::vector<double>& cost, double slack) {
  give_.clear();
  take_.clear();
  guests_ = 0;
  int keep = static_cast<int>(cost.size());
  double mine = std::accumulate(cost.begin(), cost.end(), 0.);
  MPI_Allgather(&mine, 1, MPI_DOUBLE, load_.data(), 1, MPI_DOUBLE, comm_);
  const double mean = std::accumulate(load_.begin(), load_.end(), 0.) / ranks_, least = slack * mean;
  // Every rank pairs givers and takers in the same order, so no further agreement is needed.
  std::vector<double> excess(ranks_);
  for (int r = 0; r < ranks_; ++r) excess[r] = load_[r] - mean;
  for (int g = 0, t = 0;;) {
    while (g < ranks_ && excess[g] <= least) ++g;
    while (t < ranks_ && excess[t] >= -least) ++t;
    if (g == ranks_ || t == ranks_) break;
    const double amount = std::min(excess[g], -excess[t]);
    if (g == rank_) {
      double sum = 0;
      int first = keep;
      while (first > 0 && sum + 0.5 * cost[first - 1] < amount) sum += cost[--first];
      give_.push_back({t, first, keep - first});
      keep = first;
    }
    if (t == rank_) take_.push_back({g, 0, 0});
    excess[g] -= amount;
    excess[t] += amount;
  }
  std::vector<MPI_Request> req;
  for (Part& p : take_) MPI_Irecv(&p.count, 1, MPI_INT, p.rank, 0, comm_, &req.emplace_back());
  for (Part& p : give_) MPI_Isend(&p.count, 1, MPI_INT, p.rank, 0, comm_, &req.emplace_back());
  MPI_Waitall(static_cast<int>(req.size()), req.data(), MPI_STATUSES_IGNORE);
  for (Part& p : take_) { p.first = guests_; guests_ += p.count; }
  return keep;
}

void Share::move(const double* from, double* to, int width, bool outward) const {
  const std::vector<Part>&src = outward ? give_ : take_, &dst = outward ? take_ : give_;
  std::vector<MPI_Request> req(src.size() + dst.size());
  size_t n = 0;
  for (const Part& p : dst) MPI_Irecv(to + size_t(p.first) * width, p.count * width, MPI_DOUBLE, p.rank, 1, comm_, &req[n++]);
  for (const Part& p : src) MPI_Isend(from + size_t(p.first) * width, p.count * width, MPI_DOUBLE, p.rank, 1, comm_, &req[n++]);
  MPI_Waitall(static_cast<int>(n), req.data(), MPI_STATUSES_IGNORE);
}

}  // namespace cf2d::balance
