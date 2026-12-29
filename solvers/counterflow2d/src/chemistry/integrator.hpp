// Integrates dc/dt = omega(c, T), dT/dt = -sum(h omega)/sum(c cp) for many independent cells, W at a time (one per SIMD lane), at the
// density of the start (OpenFOAM's choice, for comparisons) or at constant pressure with a transport source (the flow solver's).
// Method: ROS34PW2, a third-order W-method, with a sparse Jacobian that leaves out the third-body derivatives.
#pragma once
#include <memory>
#include <vector>

#include "chemistry/mechanism.hpp"

namespace cf2d::chemistry {

struct Tolerance {
  double rel = 1e-4;
  double abs_c = 1e-12;                   // kmol/m^3
  double abs_t = 1e-4;                    // K
  int stages = 4;                         // 4: ROS34PW2, order 3; 2: ROS2, order 2
};

// Factorised matrices of the flow solver's cells, kept in 32 bits from one flow step to the next. A cell has one if its last integration
// was a single step over all of dt.
struct Kept {
  int max_age = 5;                        // how often a matrix is used again before it is renewed (uses, not flow steps)
  double dt_change = 0.02;                // the matrix holds 1/dt, so dt may differ only by this much
  std::vector<float> lu;
  std::vector<double> h;                  // the step it was made for; 0: none
  std::vector<int> age;
  void resize(int cells, int entries);    // empty, for so many cells
  bool usable(int cell, double dt, double h_try) const;   // h_try: the step the cell would try first
};

struct Stats {
  long steps = 0, rejected = 0;           // over cells
  long kept = 0, kept_failed = 0;         // of these: steps with a kept matrix, and tries with one that failed the error test
  long lane_steps = 0;                    // vector steps * W; steps + rejected < lane_steps means idle lanes
  int lu_nonzeros = 0;
  // Time per part [s], filled only in a build with CF2D_CHEM_PROFILE: rate constants and thermodynamics (all stages), rates of progress
  // and sums with and without the Jacobian, LU, triangular solves, the rest (stage sums, error, step control, loading cells).
  enum Part { constants, rates_jacobian, rates, lu, solves, rest, parts };
  double seconds[parts] = {};
};

class Integrator {
 public:
  explicit Integrator(const Mechanism& m);
  ~Integrator();
  // y: cells x (species + 1), row = c_1..c_n [kmol/m^3], T [K]; advanced over dt in place. h: per cell, the first step to try;
  // on exit, the one that worked, for the next flow step. steps: per cell, steps taken (the load-balancing cost); may be null.
  void advance(int cells, double dt, double* y, double* h, const Tolerance& tol, Stats& stats, int* steps = nullptr) const;
  // The flow solver's form: constant pressure p [Pa] and a constant source, the transport rate that balances the chemistry (ADR-0011).
  // y: cells x (species + 1), row = moles per mass n_i = Y_i/W_i [kmol/kg], T [K]. source, same shape: dn_i/dt [kmol/(kg s)] and the
  // rate of the absolute enthalpy (formation + sensible) [J/(kg s)]; null = none. Solves dn/dt = omega/rho + source with
  // rho = p/(R T sum(n)). Nothing is clipped on exit, so (y_out - y_in)/dt - source is the mean chemical rate and conserves the elements.
  // tol.abs_c is then in kmol/kg. With `kept`, row r uses and renews the matrix of cell id[r].
  void advance_constant_pressure(int cells, double dt, double p, double* y, const double* source, double* h, const Tolerance& tol, Stats& stats,
                                 int* steps = nullptr, Kept* kept = nullptr, const int* id = nullptr) const;
  int entries() const;                    // of one factorised matrix
  // One cell's right-hand side, for checks against other codes.
  void rhs(const double* y, double* dydt) const;

 private:
  struct Tables;
  struct Lanes;
  void run(int cells, const int* rows, double dt, double p, double* y, const double* source, double* h, const Tolerance& tol, Stats& stats, int* steps,
           Kept* kept, const int* id) const;
  void step_with_kept(const std::vector<int>& rows, double dt, double p, double* y, const double* source, double* h, const Tolerance& tol, Stats& stats, int* steps,
                      Kept& kept, const int* id, std::vector<int>& failed) const;
  std::unique_ptr<Tables> t_;
};

}  // namespace cf2d::chemistry
