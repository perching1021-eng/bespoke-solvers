// div((1/rho) grad x) = f on a Block: Neumann at the inlets (x ends), x = 0 on the outlet faces (y ends).
// Conjugate gradients, preconditioned by the exact solve for constant density: cosine transform in x, tridiagonal in y.
// All data moves inside one row or one column of blocks, never between all ranks.
#pragma once
#include <fftw3.h>

#include <vector>

#include "grid/block.hpp"

namespace cf2d::flow {

// Moves row-major data between two splits of the same index plane (one rectangle per rank).
class Remap {
 public:
  struct Rect { int x0, x1, y0, y1; };
  Remap(MPI_Comm comm, const Rect& from, const Rect& to);
  void forward(const double* a, double* b) { run(a, b, from_, to_, cut_, back_); }
  void backward(const double* b, double* a) { run(b, a, to_, from_, back_, cut_); }

 private:
  struct Side { std::vector<Rect> rect; std::vector<int> count, offset; };
  void run(const double* a, double* b, const Rect& ra, const Rect& rb, const Side& out, const Side& in);
  MPI_Comm comm_;
  Rect from_, to_;
  Side cut_, back_;                          // the parts of my `from` rectangle other ranks need, and the parts of `to` they send
  std::vector<double> send_, recv_;
};

class Pressure {
 public:
  Pressure(grid::Block& b, double dx, double dy);
  ~Pressure();
  Pressure(const Pressure&) = delete;
  Pressure& operator=(const Pressure&) = delete;
  // rx, ry: 1/rho on the west and south faces. x needs no first guess; its halo and ghosts are filled on exit. Stops when the residual
  // is below tol times that of x = 0, or its rms below `floor` (in the units of f). Returns the iterations, 0 if f is below `floor`. Collective.
  int solve(const double* rx, const double* ry, const grid::Field& f, grid::Field& x, double tol, double floor = 0);

 private:
  void precondition(const grid::Field& r, grid::Field& z);
  void ghosts(grid::Field& x);
  grid::Block& b_;
  const double dx_, dy_;
  MPI_Comm row_, column_;                    // the ranks of my row and of my column of blocks
  Remap::Rect block_, lines_x_, lines_y_;    // lines_y_: x counts cosine modes
  Remap to_x_, to_y_;                        // block to x lines, within the row; block to y lines, within the column
  std::vector<double> own_, xl_, yl_, pivot_, lower_;   // work arrays; the factorised tridiagonal systems
  fftw_plan dct_ = nullptr, idct_ = nullptr;
  grid::Field r_, z_, d_, ad_;
};

}  // namespace cf2d::flow
