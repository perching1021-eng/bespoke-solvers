// Integrates dc/dt = omega(c, T), dT/dt = -sum(h omega)/sum(c cp) for many independent cells, W at a time (one per SIMD lane).
// Method: ROS34PW2, a third-order W-method, with a sparse Jacobian that leaves out the third-body derivatives.
#pragma once
#include <memory>

#include "chemistry/mechanism.hpp"

namespace cf2d::chemistry {

struct Tolerance {
  double rel = 1e-4;
  double abs_c = 1e-12;                   // kmol/m^3
  double abs_t = 1e-4;                    // K
};

struct Stats {
  long steps = 0, rejected = 0;           // over cells
  long lane_steps = 0;                    // vector steps * W; steps + rejected < lane_steps means idle lanes
  int lu_nonzeros = 0;
};

class Integrator {
 public:
  explicit Integrator(const Mechanism& m);
  ~Integrator();
  // y: cells x (species + 1), row = c_1..c_n [kmol/m^3], T [K]; advanced over dt in place. h: per cell, the first step to try;
  // on exit, the one that worked, for the next flow step. steps: per cell, steps taken (the load-balancing cost); may be null.
  void advance(int cells, double dt, double* y, double* h, const Tolerance& tol, Stats& stats, int* steps = nullptr) const;
  // One cell's right-hand side, for checks against other codes.
  void rhs(const double* y, double* dydt) const;

 private:
  struct Tables;
  std::unique_ptr<Tables> t_;
};

}  // namespace cf2d::chemistry
