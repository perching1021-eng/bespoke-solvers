// Moves rows of work from overloaded to underloaded ranks and the results back.
#pragma once
#include <mpi.h>

#include <vector>

namespace cf2d::balance {

class Share {
 public:
  explicit Share(MPI_Comm comm);
  // Decides which of my rows other ranks do, from the predicted cost of each row: always my last ones. Collective.
  // Returns how many rows I keep; guests() is how many I get. Ranks within `slack` of the mean load neither give nor take.
  int plan(const std::vector<double>& cost, double slack = 0.03);
  int guests() const { return guests_; }
  // Sends the rows I give away and receives my guests (`width` doubles per row), and the way back for their results.
  void out(const double* mine, double* guests, int width) const { move(mine, guests, width, true); }
  void back(const double* guests, double* mine, int width) const { move(guests, mine, width, false); }

 private:
  struct Part { int rank, first, count; };   // rows [first, first + count) of `mine` or of `guests`
  void move(const double* from, double* to, int width, bool outward) const;
  MPI_Comm comm_;
  int rank_, ranks_, guests_ = 0;
  std::vector<double> load_;
  std::vector<Part> give_, take_;
};

}  // namespace cf2d::balance
