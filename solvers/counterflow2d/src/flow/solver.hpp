// One time step of the low-Mach counterflow flame (ADR-0011): balanced chemistry, scalar transport, momentum, pressure.
#pragma once
#include <string>
#include <vector>

#include "balance/share.hpp"
#include "chemistry/integrator.hpp"
#include "flow/pressure.hpp"
#include "flow/rkl2.hpp"
#include "gas/gas.hpp"
#include "grid/block.hpp"

namespace cf2d::flow {

struct Stream {                              // gas entering through a boundary
  double velocity = 0;                       // towards the flame [m/s]; unused at the outlets
  double temperature = 293;
  std::vector<double> mass_fraction;         // per species
};

struct Problem {
  double lx = 0.02, ly = 0.02;               // m
  double pressure = 1e5;                     // Pa
  double t_start = 2000;                     // the domain starts at rest, full of the outlet gas at this temperature
  Stream fuel, air, outlet;                  // west, east, and what comes back in through south and north
};

struct Numerics {
  double courant = 0.4, dt_max = 1e-3;
  double first = 0.125;                      // first step, over the largest one an explicit diffusion step could take on this mesh
  double change = 0.02;                      // step control: largest change of T in a step beyond a linear trend, over t_start
  double pressure_tol = 1e-3;
  double pressure_abs = 0;                   // [1/s] the pressure solve also stops when the rms error of the velocity divergence is below this
  double mass_time = 1e-3;                   // a cell's mass defect decays over this time [s], or over ten steps if that is longer; 0: never
  chemistry::Tolerance chemistry{1e-4, 1e-10, 1e-3};   // abs_c in kmol/kg
  double keep_rate = 0;                      // a cell keeps its mean chemical rate until its state or its source moved by this many tolerances; 0: never
  double keep_cold = 1, cold = 800;          // cells below `cold` K may move by keep_cold times as many tolerances; 1: no difference
  bool balance = true;                       // share the chemistry between ranks by measured cost
  double scalar_cache = 1000;                // kB: as many scalars as fit go through the transport stages together; 0: all. Few: less memory traffic, more messages
  bool elements = false;                     // measure the error of each element's total (Solver::element_error)
};

struct Report {                              // of the last step, over all ranks
  double dt = 0, t_max = 0, heat = 0;        // heat release [W per m depth]
  double mass_error = 0;                     // mass in the domain minus what the fluxes brought in, over the mass in the domain
  int stages = 0, iterations = 0;            // RKL2 stages, pressure iterations
};

struct Work { long cells = 0, integrated = 0, steps = 0, rejected = 0, lane_steps = 0; };   // chemistry of this rank: cell steps, those integrated

struct Seconds { double choose = 0, pack = 0, wait = 0, kernel = 0, chemistry = 0, scalars = 0, properties = 0, momentum = 0, pressure = 0; };   // of this rank; chemistry = choosing the cells + packing + moving work and waiting + kernel

class Solver {
 public:
  Solver(grid::Block& b, const chemistry::Mechanism& m, int inert, const Problem& p, const Numerics& n);
  // One step, ending at t_stop or earlier. Collective.
  const Report& step(double t_stop);

  double t = 0;
  long steps = 0;
  Seconds seconds;
  Work work;
  std::string save_chemistry;                // if set, the next step writes the rows it gives to the chemistry kernel to this file (one rank only)
  const gas::Gas gas;
  // With Numerics::elements, per element of the mechanism, for the last step: its mass in the domain, minus that at the start, minus what
  // crossed the boundaries, over the mass of all gas in the domain.
  std::vector<double> element_error;
  // Scalars (gas.hpp), their mean chemical rates over the last step, velocity (u, then v), pressure without p0, temperature, and the
  // properties rho, mu, alpha. Between steps the halos of q, w and p are valid and are used: change these fields only with their halos.
  grid::Field q, rate, w, p, T, prop;

 private:
  using Field = grid::Field;
  struct Inflow { std::vector<double> q; double rho, mu, alpha; };
  Inflow inflow(const Stream& s) const;
  double next_dt(double t_stop);
  void mass_fluxes(double dt);
  void react(double dt);
  void transport_weights(const Field& prop, bool advect);
  template <class Real>
  void scalar_ghosts(Real* z, int first, int count, int on, bool exchange);
  void advance_scalars(double dt, const Rkl2& rkl);
  void element_shares(const double* z, int first, int count, int k, double* share) const;
  std::vector<double> element_mass() const;
  std::vector<double> element_inflow(const double* z, int first, int count) const;
  void update_state(double dt);
  void property_ghosts();
  void expansion_rate(double dt);
  void velocity_ghosts(Field& w, bool exchange);
  void momentum_rhs(Field& w, Field& out, bool exchange);
  void advance_momentum(double dt, const Rkl2& rkl);
  void project(double dt);
  void finish(double dt);

  grid::Block& b_;
  const chemistry::Integrator chem_;
  const Problem prob_;
  const Numerics num_;
  const double dx_, dy_;
  const int n_, nq_;                         // length of one field; number of scalars
  int block_;                                // how many scalars go through the RKL2 stages together, the same on all ranks
  balance::Share share_;
  Pressure poisson_;
  const Inflow fuel_, air_, back_;
  Report rep_;
  double dt_old_ = 0, change_ = 0, mass0_ = 0, mass_in_ = 0;
  std::vector<double> share_q_, share_1_;    // an element's share of a cell's mass = share_1 + sum over scalars of share_q * q
  std::vector<double> element0_, element_in_;   // each element's mass at the start (all ranks), and what crossed this rank's boundaries since
  double spectral_ = 0;                      // largest diffusive eigenvalue [1/s]
  std::vector<double> h_;                    // the step the chemistry kernel starts each cell with
  Field q_ref_, transport_ref_, T_ref_;      // state and transport rate at each cell's last integration; the inert's slots hold its moles and their rate
  std::vector<double> pack_y_, pack_src_, pack_h_;   // the kernel's rows, for the cells being integrated
  std::vector<int> list_;                    // those cells
  std::vector<double> steps_, cost_;         // integration steps each cell took last time; the same for the cells being integrated
  std::vector<int> taken_;
  Field transport_, rate_old_, dT_, w_old_, p_old_, prop_old_;
  Field m_;                                  // mass fluxes at the half step through the west and south faces
  Field weight_;                             // west, east, south, north neighbour weights, for the species and then for h
  Field defect_;                             // mass per volume that the fluxes brought into a cell and its density does not show
  Field cp_, prop_mid_, w_mid_, rf_, ps_, expand_, div_, dp_, sxx_, syy_, sxy_;
  std::vector<float> a_, bb_, c_, m0_;       // RKL2 stages (changes since the start of the step) and the first rate times dt, of `block_` scalars
  std::vector<float> weight32_;              // dt * weight_
  std::vector<double> row_rate_;             // rates of all scalars in one row of cells
};

}  // namespace cf2d::flow
