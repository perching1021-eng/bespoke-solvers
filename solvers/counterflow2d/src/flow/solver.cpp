#include "flow/solver.hpp"

#include <algorithm>
#include <cmath>

#include "chemistry/simd_math.hpp"
#include <cstdio>
#include <cstdlib>
#include <random>

namespace cf2d::flow {

// O-034, test switches from the environment; never for main.
//   O34_STEPS file of time steps to take, O34_SPLIT each of them in so many equal parts; O34_EPS relative disturbance of the start temperature:
//   O34_FIRST first step over the largest explicit one;
//   O34_CELL "i j" in one cell, otherwise random in all; O34_SEED; O34_NOCHEM no chemistry; O34_OWN gas coming in through an outlet has the state of its cell.
namespace {
struct Test {
  std::vector<double> steps;
  int split = 1, ci = -1, cj = -1, seed = 1;
  double eps = 0;
  bool nochem = false, own = false;
  Test() {
    auto e = [](const char* n) { return std::getenv(n); };
    if (e("O34_SPLIT")) split = std::atoi(e("O34_SPLIT"));
    if (e("O34_SEED")) seed = std::atoi(e("O34_SEED"));
    if (e("O34_EPS")) eps = std::atof(e("O34_EPS"));
    if (e("O34_CELL")) std::sscanf(e("O34_CELL"), "%d %d", &ci, &cj);
    nochem = e("O34_NOCHEM");
    own = e("O34_OWN");
    if (e("O34_STEPS")) {
      FILE* f = std::fopen(e("O34_STEPS"), "r");
      if (!f) grid::fatal("O34_STEPS: cannot open");
      for (double x; std::fscanf(f, "%lf", &x) == 1;) steps.push_back(x);
      std::fclose(f);
    }
  }
};
const Test test_;
}  // namespace

Solver::Inflow Solver::inflow(const Stream& s) const {
  Inflow r;
  r.q = gas.scalars(s.mass_fraction, s.temperature);
  std::vector<const double*> z(gas.species);
  for (int k = 0; k < gas.species; ++k) z[k] = &r.q[k];
  double T = s.temperature, cp;
  gas.state(1, z.data(), &T, &r.rho, &r.mu, &r.alpha, &cp);
  return r;
}

Solver::Solver(grid::Block& b, const chemistry::Mechanism& m, int inert, const Problem& prob, const Numerics& num)
    : gas(m, inert, prob.pressure), b_(b), chem_(m), prob_(prob), num_(num), dx_(prob.lx / b.gnx), dy_(prob.ly / b.gny), n_(b.size()),
      nq_(gas.species), share_(b.comm), poisson_(b, dx_, dy_), fuel_(inflow(prob.fuel)), air_(inflow(prob.air)), back_(inflow(prob.outlet)) {
  const int cells = b.nx * b.ny;
  const double fields = 4;                   // that the stages of advance_scalars read or write per scalar
  block_ = num.scalar_cache > 0 ? std::clamp(static_cast<int>(1e3 * num.scalar_cache / (fields * sizeof(float) * n_)), 1, nq_) : nq_;
  MPI_Allreduce(MPI_IN_PLACE, &block_, 1, MPI_INT, MPI_MIN, b.comm);
  h_.assign(cells, num.dt_first);
  steps_.assign(cells, 1);
  for (Field* f : {&q, &rate, &transport_, &rate_old_, &q_ref_, &transport_ref_}) f->assign(size_t(nq_) * n_, 0.);
  for (auto* f : {&a_, &bb_, &c_, &m0_}) f->assign(size_t(block_) * n_, 0.f);
  row_rate_.resize(size_t(nq_) * b.nx);
  for (Field* f : {&w, &w_old_, &w_mid_, &m_, &rf_}) f->assign(2 * n_, 0.);
  for (Field* f : {&prop, &prop_old_, &prop_mid_}) f->assign(3 * n_, 0.);
  for (Field* f : {&p, &p_old_, &ps_, &dp_, &dT_, &T_ref_, &cp_, &expand_, &defect_, &div_, &sxx_, &syy_, &sxy_}) f->assign(n_, 0.);
  weight_.assign(8 * n_, 0.);
  weight32_.assign(8 * n_, 0.f);
  T.assign(n_, prob.t_start);
  const std::vector<double> q0 = gas.scalars(prob.outlet.mass_fraction, prob.t_start);
  for (int s = 0; s < nq_; ++s) std::fill_n(&q[size_t(s) * n_], n_, q0[s]);
  if (test_.eps != 0) {
    std::mt19937_64 random(test_.seed);
    for (int j = 0; j < b.gny; ++j)
      for (int i = 0; i < b.gnx; ++i) {
        const double z = 2 * (random() >> 11) * 0x1p-53 - 1, d = test_.ci < 0 ? z : (i == test_.ci && j == test_.cj);
        const int li = i - b.x0, lj = j - b.y0;
        if (li < 0 || lj < 0 || li >= b.nx || lj >= b.ny) continue;
        T[b.at(li, lj)] = prob.t_start * (1 + test_.eps * d);
        const std::vector<double> x = gas.scalars(prob.outlet.mass_fraction, T[b.at(li, lj)]);
        for (int s = 0; s < nq_; ++s) q[size_t(s) * n_ + b.at(li, lj)] = x[s];
      }
  }
  for (int j = -1; j <= b.ny; ++j) {
    if (b.west) w[b.at(0, j)] = prob.fuel.velocity;
    if (b.east) w[b.at(b.nx, j)] = -prob.air.velocity;
  }
  velocity_ghosts(w);
  w_old_ = w;
  std::vector<const double*> z(nq_);
  for (int s = 0; s < nq_; ++s) z[s] = &q[size_t(s) * n_];
  gas.state(n_, z.data(), T.data(), &prop[0], &prop[n_], &prop[2 * n_], cp_.data());
  property_ghosts();
  prop_old_ = prop;
  for (int j = 0; j < b.ny; ++j)
    for (int i = 0; i < b.nx; ++i) mass0_ += prop[b.at(i, j)] * dx_ * dy_;
  MPI_Allreduce(MPI_IN_PLACE, &mass0_, 1, MPI_DOUBLE, MPI_SUM, b.comm);
  if (num.elements) {
    const size_t ne = m.elements.size();
    if (ne == 0) grid::fatal("elements: the thermo file does not give the elements of every species");
    share_q_.assign(ne * nq_, 0.);
    for (size_t e = 0; e < ne; ++e) {
      share_1_.push_back(m.element_mass[inert * ne + e]);     // the inert is what the other species leave
      for (int a = 0; a < nq_; ++a)
        if (a != inert) share_q_[e * nq_ + a] = m.weight[a] * (m.element_mass[a * ne + e] - share_1_[e]);
    }
    element_in_.assign(ne, 0.);
    element_error.assign(ne, 0.);
    element0_ = element_mass();
  }
}

const Report& Solver::step(double t_stop) {
  double t0 = MPI_Wtime();
  auto lap = [&](double& sum) { const double t1 = MPI_Wtime(); sum += t1 - t0; t0 = t1; };
  const double dt = next_dt(t_stop);
  if (steps == 0) dt_old_ = dt;
  mass_fluxes(dt);
  const Rkl2 rkl(1.25 * dt * spectral_ / 2);  // forward Euler is stable up to 2 / spectral; 1.25: the state moves within the step
  rep_.stages = rkl.stages;
  lap(seconds.scalars);
  react(dt);
  lap(seconds.chemistry);
  transport_weights(prop_mid_, true);
  advance_scalars(dt, rkl);
  lap(seconds.scalars);
  update_state(dt);
  expansion_rate(dt);
  lap(seconds.properties);
  advance_momentum(dt, rkl);
  lap(seconds.momentum);
  project(dt);
  lap(seconds.pressure);
  finish(dt);
  return rep_;
}

// The convective limit, at most 20 % growth, and a limit on how much T departs from a linear trend, which sees the start and any ignition.
double Solver::next_dt(double t_stop) {
  double co = 0, diff = 0;
  const double *u = w.data(), *v = u + n_, *rho = prop.data(), *mu = rho + n_, *al = mu + n_;
  for (int j = 0; j < b_.ny; ++j)
    for (int i = 0; i < b_.nx; ++i) {
      const int k = b_.at(i, j);
      co = std::max(co, 0.5 * ((std::fabs(u[k]) + std::fabs(u[k + 1])) / dx_ + (std::fabs(v[k]) + std::fabs(v[k + b_.row()])) / dy_));
      diff = std::max(diff, std::max(al[k], 4. / 3 * mu[k]) / rho[k]);
    }
  double g[3] = {co, diff, change_};
  MPI_Allreduce(MPI_IN_PLACE, g, 3, MPI_DOUBLE, MPI_MAX, b_.comm);
  spectral_ = 4 * g[1] * (1 / (dx_ * dx_) + 1 / (dy_ * dy_));
  double dt = num_.dt_first;
  if (const char* f = std::getenv("O34_FIRST")) dt = std::atof(f) * 2 / spectral_;   // the first step over the largest explicit one
  if (steps) {
    const double f = std::sqrt(num_.change / std::max(g[2], 1e-30));
    dt = std::min({dt_old_ * std::min(1.2, std::max(0.3, f)), num_.courant / std::max(g[0], 1e-30), num_.dt_max});
  }
  if (!test_.steps.empty()) {
    const size_t k = steps / test_.split;
    if (k < test_.steps.size()) return test_.steps[k] / test_.split;
  }
  const double left = t_stop - t;
  const double n = std::max(1., std::ceil(left / dt - 1e-9));
  return n < 20 ? left / n : dt;             // land on t_stop with even steps
}

// Mass fluxes at the half step, extrapolated in time. Density on a face: that of the mean specific volume, so that the flux divergence
// matches the velocity divergence the pressure solve sets.
void Solver::mass_fluxes(double dt) {
  const double e = 0.5 * dt / dt_old_;
  for (int k = 0; k < 2 * n_; ++k) w_mid_[k] = w[k] + e * (w[k] - w_old_[k]);
  for (int k = 0; k < 3 * n_; ++k) prop_mid_[k] = std::max(0.5 * prop[k], prop[k] + e * (prop[k] - prop_old_[k]));
  const double *u = w_mid_.data(), *v = u + n_, *r = prop_mid_.data();
  double *mx = m_.data(), *my = mx + n_;
  const int nx = b_.nx, ny = b_.ny, row = b_.row();
  for (int j = -1; j <= ny; ++j)
    for (int i = 0; i <= nx; ++i) { const int k = b_.at(i, j); mx[k] = u[k] * 2 / (1 / r[k] + 1 / r[k - 1]); }
  for (int j = 0; j <= ny; ++j)
    for (int i = -1; i <= nx; ++i) { const int k = b_.at(i, j); my[k] = v[k] * 2 / (1 / r[k] + 1 / r[k - row]); }
  double in = 0;
  if (b_.south && !test_.own) for (int i = -1; i <= nx; ++i) { const int k = b_.at(i, 0); if (v[k] > 0) my[k] = v[k] * back_.rho; }
  if (b_.north && !test_.own) for (int i = -1; i <= nx; ++i) { const int k = b_.at(i, ny); if (v[k] < 0) my[k] = v[k] * back_.rho; }
  for (int j = -1; j <= ny; ++j) {
    if (b_.west) { const int k = b_.at(0, j); mx[k] = u[k] * fuel_.rho; my[k - 1] = my[k]; }
    if (b_.east) { const int k = b_.at(nx, j); mx[k] = u[k] * air_.rho; my[k] = my[k - 1]; }
  }
  if (b_.south) std::copy_n(&mx[b_.at(0, 0)], nx + 1, &mx[b_.at(0, -1)]);        // the outlet face of v sees the flux of its one cell
  if (b_.north) std::copy_n(&mx[b_.at(0, ny - 1)], nx + 1, &mx[b_.at(0, ny)]);
  for (int j = 0; j < ny; ++j) {
    if (b_.west) in += mx[b_.at(0, j)] * dy_;
    if (b_.east) in -= mx[b_.at(nx, j)] * dy_;
  }
  for (int i = 0; i < nx; ++i) {
    if (b_.south) in += my[b_.at(i, 0)] * dx_;
    if (b_.north) in -= my[b_.at(i, ny)] * dx_;
  }
  mass_in_ += in * dt;
}

// Chemistry over the step at constant pressure, balanced by the transport rate of the last step.
void Solver::react(double dt) {
  if (test_.nochem) return;
  const int nx = b_.nx, cells = nx * b_.ny, inert = gas.inert, m = nq_ + 1;
  const auto& tol = num_.chemistry;
  double now = MPI_Wtime();
  auto lap = [&](double& sum) { const double t1 = MPI_Wtime(); sum += t1 - now; now = t1; };
  for (int a = 0; a < nq_; ++a) {            // rate_old = rate; they differ only in the cells of the last list
    const double* r = &rate[size_t(a) * n_];
    double* r1 = &rate_old_[size_t(a) * n_];
    for (const int c : list_) { const int k = b_.at(c % nx, c / nx); r1[k] = r[k]; }
  }
  // The cells to integrate. In a settling flame most rates stop changing long before the end. The test runs over the fields; only the cells that fail it
  // are put into the kernel's rows.
  list_.clear();
  const bool test = steps && num_.keep_rate > 0;
  std::vector<double> buffer(3 * nx);
  double *moved = buffer.data(), *left = moved + nx, *dm = left + nx;   // the inert's mass fraction and minus the mass rate of the others
  for (int j = 0; j < b_.ny; ++j) {
    const int k0 = b_.at(0, j);
    if (test) {
      std::fill_n(moved, nx, 0.);
      std::fill_n(left, nx, 1.);
      std::fill_n(dm, nx, 0.);
      const double abs_c = tol.abs_c, rel = tol.rel;
      for (int a = 0; a < nq_; ++a) {
        if (a == inert) continue;
        const size_t o = size_t(a) * n_ + k0;
        const double *y = &q[o], *r = &transport_[o], *y0 = &q_ref_[o], *r0 = &transport_ref_[o], w = gas.weight[a];
#pragma omp simd
        for (int i = 0; i < nx; ++i) {
          left[i] -= w * y[i];
          dm[i] -= w * r[i];
          moved[i] = chemistry::vmax(moved[i], chemistry::vmax(std::fabs(y[i] - y0[i]), dt * std::fabs(r[i] - r0[i])) / (abs_c + rel * std::fabs(y0[i])));
        }
      }
      const size_t o = size_t(inert) * n_ + k0;
      const double *y0 = &q_ref_[o], *r0 = &transport_ref_[o], *t = &T[k0], *t0 = &T_ref_[k0], w = gas.weight[inert];
#pragma omp simd
      for (int i = 0; i < nx; ++i) {
        moved[i] = chemistry::vmax(moved[i], chemistry::vmax(std::fabs(left[i] / w - y0[i]), dt * std::fabs(dm[i] / w - r0[i])) / (abs_c + rel * std::fabs(y0[i])));
        moved[i] = chemistry::vmax(moved[i], std::fabs(t[i] - t0[i]) / (tol.abs_t + rel * t0[i]));
      }
    }
    for (int i = 0; i < nx; ++i) {
      const double times = T[k0 + i] < num_.cold ? num_.keep_cold : 1;
      if (!test || moved[i] > num_.keep_rate * times) list_.push_back(j * nx + i);
    }
  }
  lap(seconds.choose);
  const int busy = static_cast<int>(list_.size());
  cost_.resize(busy);
  for (int l = 0; l < busy; ++l) cost_[l] = steps_[list_[l]];
  const int keep = num_.balance ? share_.plan(cost_) : busy, guests = num_.balance ? share_.guests() : 0;
  // My rows, then room for the guests'. The rows given away come back into their old places.
  pack_y_.resize(size_t(busy + guests) * m);
  pack_src_.resize(pack_y_.size());
  pack_h_.resize(busy + guests);
  taken_.assign(busy + guests, 0);
  for (int l = 0; l < busy; ++l) {
    const int c = list_[l], k = b_.at(c % nx, c / nx);
    double *y = &pack_y_[size_t(l) * m], *src = &pack_src_[size_t(l) * m], mass = 1, dm = 0, dh = transport_[size_t(inert) * n_ + k];
    for (int a = 0; a < nq_; ++a) {
      if (a == inert) continue;
      const size_t o = size_t(a) * n_ + k;
      q_ref_[o] = y[a] = q[o];
      transport_ref_[o] = src[a] = transport_[o];
      mass -= gas.weight[a] * y[a];
      dm -= gas.weight[a] * src[a];
      dh += gas.h_form[a] * src[a];
    }
    q_ref_[size_t(inert) * n_ + k] = y[inert] = mass / gas.weight[inert];
    transport_ref_[size_t(inert) * n_ + k] = src[inert] = dm / gas.weight[inert];
    T_ref_[k] = y[nq_] = T[k];
    src[nq_] = dh + gas.h_form[inert] * src[inert];
    pack_h_[l] = h_[c];
  }
  double *gy = pack_y_.data() + size_t(busy) * m, *gs = pack_src_.data() + size_t(busy) * m, *gh = pack_h_.data() + busy;
  if (!save_chemistry.empty()) {              // for chem_check balanced: cells, unknowns, dt, p; then per cell its row, its source, its first step
    FILE* f = b_.ranks == 1 ? std::fopen(save_chemistry.c_str(), "w") : nullptr;
    if (!f) grid::fatal("cannot save the chemistry's input (needs one rank)");
    std::fprintf(f, "%d %d %.17g %.17g\n", busy, m, dt, prob_.pressure);
    for (int l = 0; l < busy; ++l) {
      for (const Field* v : {&pack_y_, &pack_src_}) for (int a = 0; a < m; ++a) std::fprintf(f, "%.12g ", (*v)[size_t(l) * m + a]);
      std::fprintf(f, "%.6g\n", pack_h_[l]);
    }
    std::fclose(f);
    save_chemistry.clear();
  }
  chemistry::Stats stats;
  auto integrate = [&](int rows, double* y, const double* s, double* h, int* steps) {
    if (rows) chem_.advance_constant_pressure(rows, dt, prob_.pressure, y, s, h, tol, stats, steps);
  };
  lap(seconds.pack);
  if (num_.balance) { share_.out(pack_y_.data(), gy, m); share_.out(pack_src_.data(), gs, m); share_.out(pack_h_.data(), gh, 1); }
  lap(seconds.wait);
  integrate(keep, pack_y_.data(), pack_src_.data(), pack_h_.data(), taken_.data());
  integrate(guests, gy, gs, gh, taken_.data() + busy);
  lap(seconds.kernel);
  cost_.assign(taken_.begin(), taken_.end());
  if (num_.balance) { share_.back(gy, pack_y_.data(), m); share_.back(gh, pack_h_.data(), 1); share_.back(cost_.data() + busy, cost_.data(), 1); }
  lap(seconds.wait);
  work.cells += cells;
  work.integrated += busy;
  work.steps += stats.steps;
  work.rejected += stats.rejected;
  work.lane_steps += stats.lane_steps;
  for (int l = 0; l < busy; ++l) {
    const int c = list_[l], k = b_.at(c % nx, c / nx);
    const double *y = &pack_y_[size_t(l) * m], *s = &pack_src_[size_t(l) * m];
    h_[c] = pack_h_[l];
    steps_[c] = cost_[l];
    double dm = 0, dh = 0;
    for (int a = 0; a < nq_; ++a) {
      if (a == inert) continue;
      const double r = (y[a] - q[size_t(a) * n_ + k]) / dt - s[a];
      rate[size_t(a) * n_ + k] = r;
      dm -= gas.weight[a] * r;
      dh -= gas.h_form[a] * r;
    }
    rate[size_t(inert) * n_ + k] = dh - gas.h_form[inert] * dm / gas.weight[inert];
  }
  lap(seconds.pack);
}

// dz/dt = sum over the four neighbours of weight * (z_neighbour - z): central convection with the mass fluxes, central diffusion.
// Boundary values enter through ghosts (value = mean of cell and ghost), so walls and outlets need no other code.
void Solver::transport_weights(const Field& f, bool advect) {
  const double *mx = m_.data(), *my = mx + n_, *r = f.data();
  const int nx = b_.nx, ny = b_.ny, row = b_.row();
  const double half = advect ? 0.5 : 0;
  for (int set = 0; set < 2; ++set) {        // species diffuse with mu, h with alpha
    const double* g = f.data() + (set + 1) * n_;
    const double gf = set ? fuel_.alpha : fuel_.mu, ga = set ? air_.alpha : air_.mu, gb = set ? back_.alpha : back_.mu;
    double *ww = &weight_[4 * set * n_], *we = ww + n_, *ws = we + n_, *wn = ws + n_;
    for (int j = 0; j < ny; ++j)
      for (int i = 0; i < nx; ++i) {
        const int k = b_.at(i, j);
        const double a = 1 / (r[k] * dx_), c = 1 / (r[k] * dy_);
        const double dw = i == 0 && b_.west ? gf : 0.5 * (g[k] + g[k - 1]), de = i == nx - 1 && b_.east ? ga : 0.5 * (g[k] + g[k + 1]);
        const double ds = j == 0 && b_.south ? gb : 0.5 * (g[k] + g[k - row]), dn = j == ny - 1 && b_.north ? gb : 0.5 * (g[k] + g[k + row]);
        ww[k] = a * (dw / dx_ + half * mx[k]);
        we[k] = a * (de / dx_ - half * mx[k + 1]);
        ws[k] = c * (ds / dy_ + half * my[k]);
        wn[k] = c * (dn / dy_ - half * my[k + row]);
      }
  }
}

// Halo and boundary ghosts of the scalars first .. first + count - 1, which start at z. on = 0: of their change in a step, for which every
// boundary value is zero.
template <class Real>
void Solver::scalar_ghosts(Real* z, int first, int count, int on) {
  const int nx = b_.nx, ny = b_.ny, row = b_.row();
  const double* my = &m_[n_];
  b_.exchange_y(z, count);
  for (int s = 0; s < count; ++s) {
    Real* f = z + size_t(s) * n_;
    const Real b = static_cast<Real>(on * 2 * back_.q[first + s]);
    if (b_.south) for (int i = 0; i < nx; ++i) { const int k = b_.at(i, 0); f[k - row] = my[k] > 0 && !test_.own ? b - f[k] : f[k]; }
    if (b_.north) for (int i = 0; i < nx; ++i) { const int k = b_.at(i, ny); f[k] = my[k] < 0 && !test_.own ? b - f[k - row] : f[k - row]; }
  }
  b_.exchange_x(z, count);
  for (int s = 0; s < count; ++s) {
    Real* f = z + size_t(s) * n_;
    const Real fuel = static_cast<Real>(on * 2 * fuel_.q[first + s]), air = static_cast<Real>(on * 2 * air_.q[first + s]);
    if (b_.west) for (int j = 0; j < ny; ++j) f[b_.at(-1, j)] = fuel - f[b_.at(0, j)];
    if (b_.east) for (int j = 0; j < ny; ++j) f[b_.at(nx, j)] = air - f[b_.at(nx - 1, j)];
  }
}

// RKL2, a few scalars at a time through all stages: the stages' work arrays then stay in cache and are used again for the next few.
// The stages hold the change since the start of the step, D_j = Y_j - q, in 32 bits: transport is linear, so M(Y) = M(q) + L D, and
//   D_1 = first * dt * M(q);   D_j = mu D_{j-1} + nu D_{j-2} + dt (mu_t L D_{j-1} + (mu_t + ga_t) M(q)).
// Rounding then is relative to the change of a scalar in one step, not to the scalar.
void Solver::advance_scalars(double dt, const Rkl2& rkl) {
  const int nx = b_.nx, ny = b_.ny, row = b_.row();
  const size_t ne = element_in_.size();
  for (size_t k = 0; k < weight_.size(); ++k) weight32_[k] = static_cast<float>(dt * weight_[k]);
  Field full(ne ? size_t(block_) * n_ : 0);
  for (int first = 0; first < nq_; first += block_) {
    const int count = std::min(block_, nq_ - first);
    double* q0 = &q[size_t(first) * n_];
    float *y = a_.data(), *z = bb_.data(), *out = c_.data();   // D_{j-2}, D_{j-1}, D_j
    std::fill_n(y, size_t(count) * n_, 0.f);
    scalar_ghosts(q0, first, count, 1);
    const float c1 = static_cast<float>(rkl.first), step = static_cast<float>(dt);
    for (int s = 0; s < count; ++s) {
      const size_t o = size_t(s) * n_;
      const double *f = q0 + o, *r = &rate[size_t(first + s) * n_], *ww = &weight_[first + s == gas.inert ? 4 * n_ : 0], *we = ww + n_, *ws = we + n_, *wn = ws + n_;
      float *m0 = &m0_[o], *d = z + o;
      for (int j = 0; j < ny; ++j)
#pragma omp simd
        for (int k = b_.at(0, j); k < b_.at(nx, j); ++k) {
          m0[k] = step * static_cast<float>(ww[k] * (f[k - 1] - f[k]) + we[k] * (f[k + 1] - f[k]) + ws[k] * (f[k - row] - f[k]) + wn[k] * (f[k + row] - f[k]) + r[k]);
          d[k] = c1 * m0[k];
        }
    }
    // What crosses the boundaries goes through the same stages as the scalars, so that it is exactly what the scheme let in.
    std::vector<double> in0(ne), in_a(ne), in_b(ne), in_c(ne);
    if (ne) {
      in0 = element_inflow(q0, first, count);
      for (size_t e = 0; e < ne; ++e) in_b[e] = dt * rkl.first * in0[e];
    }
    for (int j = 2; j <= rkl.stages; ++j) {
      const Rkl2::Stage c = rkl.stage(j);
      const float mu = static_cast<float>(c.mu), nu = static_cast<float>(c.nu), cm = static_cast<float>(c.mu_t), c0 = static_cast<float>(c.mu_t + c.ga_t);
      scalar_ghosts(z, first, count, 0);
      for (int s = 0; s < count; ++s) {
        const size_t o = size_t(s) * n_;
        const float *f = z + o, *g = y + o, *m0 = &m0_[o], *ww = &weight32_[first + s == gas.inert ? 4 * n_ : 0], *we = ww + n_, *ws = we + n_, *wn = ws + n_;
        float* d = out + o;
        for (int i = 0; i < ny; ++i)
#pragma omp simd
          for (int k = b_.at(0, i); k < b_.at(nx, i); ++k)
            d[k] = mu * f[k] + nu * g[k] + c0 * m0[k]
                 + cm * (ww[k] * (f[k - 1] - f[k]) + we[k] * (f[k + 1] - f[k]) + ws[k] * (f[k - row] - f[k]) + wn[k] * (f[k + row] - f[k]));
      }
      if (ne) {
        for (size_t k = 0; k < size_t(count) * n_; ++k) full[k] = q0[k] + z[k];
        const std::vector<double> in = element_inflow(full.data(), first, count);
        for (size_t e = 0; e < ne; ++e) in_c[e] = c.mu * in_b[e] + c.nu * in_a[e] + dt * (c.mu_t * in[e] + c.ga_t * in0[e]);
        std::swap(in_a, in_b);
        std::swap(in_b, in_c);
      }
      float* old = y;
      y = z;
      z = out;
      out = old;
    }
    for (int s = 0; s < count; ++s) {
      const size_t o = size_t(s) * n_;
      const double* r = &rate[size_t(first + s) * n_];
      const float* f = z + o;
      double *d = &transport_[size_t(first + s) * n_], *f0 = q0 + o;
      for (int j = 0; j < ny; ++j)
#pragma omp simd
        for (int k = b_.at(0, j); k < b_.at(nx, j); ++k) {
          d[k] = f[k] / dt - r[k];
          f0[k] += f[k];
        }
    }
    for (size_t e = 0; e < ne; ++e) element_in_[e] += in_b[e];
  }
}

// What the scalars first .. first + count - 1, which start at z, contribute to the element shares of cell k. All of them together: the shares.
void Solver::element_shares(const double* z, int first, int count, int k, double* share) const {
  for (size_t e = 0; e < share_1_.size(); ++e) {
    share[e] = first == 0 ? share_1_[e] : 0;
    for (int a = 0; a < count; ++a) share[e] += share_q_[e * nq_ + first + a] * z[size_t(a) * n_ + k];
  }
}

// Mass of each element in the domain [kg per m depth]. Collective.
std::vector<double> Solver::element_mass() const {
  std::vector<double> sum(share_1_.size(), 0.), share(sum.size());
  for (int j = 0; j < b_.ny; ++j)
    for (int i = 0; i < b_.nx; ++i) {
      const int k = b_.at(i, j);
      element_shares(q.data(), 0, nq_, k, share.data());
      for (size_t e = 0; e < sum.size(); ++e) sum[e] += prop[k] * dx_ * dy_ * share[e];
    }
  MPI_Allreduce(MPI_IN_PLACE, sum.data(), int(sum.size()), MPI_DOUBLE, MPI_SUM, b_.comm);
  return sum;
}

// Mass of each element entering through this rank's boundary faces [kg/(m s)]: convection and diffusion of `transport_weights`, what
// the scalars first .. first + count - 1, which start at z and whose ghosts are set, contribute to it.
std::vector<double> Solver::element_inflow(const double* z, int first, int count) const {
  std::vector<double> in(share_1_.size(), 0.), cell(in.size()), ghost(in.size());
  auto face = [&](int k, int g, double flux, double diffusion, double length) {
    element_shares(z, first, count, k, cell.data());
    element_shares(z, first, count, g, ghost.data());
    for (size_t e = 0; e < in.size(); ++e) in[e] += length * (flux * 0.5 * (cell[e] + ghost[e]) + diffusion * (ghost[e] - cell[e]));
  };
  const double *mx = m_.data(), *my = mx + n_;
  const int nx = b_.nx, ny = b_.ny, row = b_.row();
  for (int j = 0; j < ny; ++j) {
    if (b_.west) { const int k = b_.at(0, j); face(k, k - 1, mx[k], fuel_.mu / dx_, dy_); }
    if (b_.east) { const int k = b_.at(nx - 1, j); face(k, k + 1, -mx[k + 1], air_.mu / dx_, dy_); }
  }
  for (int i = 0; i < nx; ++i) {
    if (b_.south) { const int k = b_.at(i, 0); face(k, k - row, my[k], back_.mu / dy_, dx_); }
    if (b_.north) { const int k = b_.at(i, ny - 1); face(k, k + row, -my[k + row], back_.mu / dy_, dx_); }
  }
  return in;
}

void Solver::update_state(double dt) {
  std::swap(prop_old_, prop);
  std::vector<const double*> z(nq_);
  std::vector<double> t_row(b_.nx);
  const double r = dt / dt_old_;
  change_ = 0;
  for (int j = 0; j < b_.ny; ++j) {
    const int k0 = b_.at(0, j);
    for (int s = 0; s < nq_; ++s) z[s] = &q[size_t(s) * n_ + k0];
    std::copy_n(&T[k0], b_.nx, t_row.data());
    gas.state(b_.nx, z.data(), &T[k0], &prop[k0], &prop[n_ + k0], &prop[2 * n_ + k0], &cp_[k0]);
    for (int i = 0; i < b_.nx; ++i) {
      const double d = T[k0 + i] - t_row[i];
      if (steps) change_ = std::max(change_, std::fabs(d - r * dT_[k0 + i]) / prob_.t_start);
      dT_[k0 + i] = d;
    }
  }
  property_ghosts();
}

// Zero gradient, except mu at the inlets, whose mean with the ghost is the inlet's value (for the shear stress there).
void Solver::property_ghosts() {
  const int nx = b_.nx, ny = b_.ny;
  b_.exchange_y(prop.data(), 3);
  for (int c = 0; c < 3; ++c) {
    double* f = &prop[c * n_];
    if (b_.south) std::copy_n(&f[b_.at(-1, 0)], nx + 2, &f[b_.at(-1, -1)]);
    if (b_.north) std::copy_n(&f[b_.at(-1, ny - 1)], nx + 2, &f[b_.at(-1, ny)]);
  }
  b_.exchange_x(prop.data(), 3);
  for (int c = 0; c < 3; ++c) {
    double* f = &prop[c * n_];
    for (int j = -1; j <= ny; ++j) {
      if (b_.west) f[b_.at(-1, j)] = c == 1 ? 2 * fuel_.mu - f[b_.at(0, j)] : f[b_.at(0, j)];
      if (b_.east) f[b_.at(nx, j)] = c == 1 ? 2 * air_.mu - f[b_.at(nx - 1, j)] : f[b_.at(nx - 1, j)];
    }
  }
}

// The velocity divergence at the end of the step: diffusion of the new state, and the chemical rate extrapolated to the end of the step.
void Solver::expansion_rate(double dt) {
  const int nx = b_.nx, row = b_.row();
  transport_weights(prop, false);
  scalar_ghosts(q.data(), 0, nq_, 1);
  const double e = steps ? dt / (dt + dt_old_) : 0;
  std::vector<const double*> d(nq_);
  for (int j = 0; j < b_.ny; ++j) {
    const int k0 = b_.at(0, j);
    for (int s = 0; s < nq_; ++s) {
      const size_t o = size_t(s) * n_;
      const double *f = &q[o], *r = &rate[o], *r1 = &rate_old_[o], *ww = &weight_[s == gas.inert ? 4 * n_ : 0], *we = ww + n_, *ws = we + n_, *wn = ws + n_;
      double* out = &row_rate_[size_t(s) * nx];
#pragma omp simd
      for (int k = k0; k < k0 + nx; ++k)
        out[k - k0] = ww[k] * (f[k - 1] - f[k]) + we[k] * (f[k + 1] - f[k]) + ws[k] * (f[k - row] - f[k]) + wn[k] * (f[k + row] - f[k]) + r[k] + e * (r[k] - r1[k]);
      d[s] = out;
    }
    gas.expansion(nx, d.data(), &T[k0], &prop[k0], &cp_[k0], &expand_[k0]);
    // The constraint alone lets density drift from what the mass fluxes say. Expand a cell that holds too much, so that the drift cannot build up.
    // The time is fixed: tied to the step alone, the correction would grow as the step shrinks and spoil the order in time.
    const double *mx = m_.data(), *my = mx + n_, *rho = prop.data(), *rho_old = prop_old_.data();
    const double decay = num_.mass_time > 0 ? 1 / std::max(num_.mass_time, 10 * dt) : 0;
#pragma omp simd
    for (int k = k0; k < k0 + nx; ++k) {
      defect_[k] += rho_old[k] - rho[k] - dt * ((mx[k + 1] - mx[k]) / dx_ + (my[k + row] - my[k]) / dy_);
      expand_[k] += decay * defect_[k] / rho[k];
    }
  }
}

// Outlets: zero normal gradient; where gas comes in, its tangential velocity is zero on the face. Inlets: no tangential velocity.
void Solver::velocity_ghosts(Field& f) {
  const int nx = b_.nx, ny = b_.ny, row = b_.row();
  double *u = f.data(), *v = u + n_;
  const double* my = &m_[n_];
  b_.exchange_y(u, 2);
  if (b_.south)
    for (int i = 0; i <= nx; ++i) {
      const int k = b_.at(i, 0);
      u[k - row] = my[k - 1] + my[k] > 0 ? -u[k] : u[k];
      v[k - row] = 2 * v[k] - v[k + row];
    }
  if (b_.north)
    for (int i = 0; i <= nx; ++i) {
      const int k = b_.at(i, ny);
      u[k] = my[k - 1] + my[k] < 0 ? -u[k - row] : u[k - row];
      v[k + row] = 2 * v[k] - v[k - row];
    }
  b_.exchange_x(u, 2);
  for (int j = -1; j <= ny + 1; ++j) {
    if (b_.west) v[b_.at(-1, j)] = -v[b_.at(0, j)];
    if (b_.east) v[b_.at(nx, j)] = -v[b_.at(nx - 1, j)];
  }
}

void Solver::momentum_rhs(Field& f, Field& out) {
  velocity_ghosts(f);
  const int nx = b_.nx, ny = b_.ny, row = b_.row();
  const double *u = f.data(), *v = u + n_, *mu = &prop_mid_[n_], *mx = m_.data(), *my = mx + n_, *rx = rf_.data(), *ry = rx + n_;
  const double ix = 1 / dx_, iy = 1 / dy_;
  for (int j = -1; j < ny; ++j)
#pragma omp simd
    for (int i = -1; i < nx; ++i) {
      const int k = b_.at(i, j);
      const double ux = (u[k + 1] - u[k]) * ix, vy = (v[k + row] - v[k]) * iy, d = 2. / 3 * (ux + vy);
      sxx_[k] = mu[k] * (2 * ux - d);
      syy_[k] = mu[k] * (2 * vy - d);
    }
  // dv/dy = 0 on an outlet face, as in reactingFoam, which leaves -2/3 mu du/dx there; set as the mean of cell and ghost
  if (b_.south) for (int i = 0; i < nx; ++i) { const int k = b_.at(i, 0); syy_[k - row] = -4. / 3 * mu[k] * (u[k + 1] - u[k]) * ix - syy_[k]; }
  if (b_.north) for (int i = 0; i < nx; ++i) { const int k = b_.at(i, ny - 1); syy_[k + row] = -4. / 3 * mu[k] * (u[k + 1] - u[k]) * ix - syy_[k]; }
  for (int j = 0; j <= ny; ++j)              // at the south-west corner of cell (i, j)
#pragma omp simd
    for (int i = 0; i <= nx; ++i) {
      const int k = b_.at(i, j);
      sxy_[k] = 0.25 * (mu[k] + mu[k - 1] + mu[k - row] + mu[k - row - 1]) * ((u[k] - u[k - row]) * iy + (v[k] - v[k - 1]) * ix);
    }
  for (int j = 0; j < ny; ++j)
#pragma omp simd
    for (int i = b_.west ? 1 : 0; i < nx; ++i) {
      const int k = b_.at(i, j);
      const double conv = mx[k] * (u[k + 1] - u[k - 1]) * 0.5 * ix + 0.25 * (my[k - 1] + my[k] + my[k + row - 1] + my[k + row]) * (u[k + row] - u[k - row]) * 0.5 * iy;
      out[k] = rx[k] * ((sxx_[k] - sxx_[k - 1] - ps_[k] + ps_[k - 1]) * ix + (sxy_[k + row] - sxy_[k]) * iy - conv);
    }
  double* ov = &out[n_];
  for (int j = 0; j < ny + (b_.north ? 1 : 0); ++j)
#pragma omp simd
    for (int i = 0; i < nx; ++i) {
      const int k = b_.at(i, j);
      const double conv = my[k] * (v[k + row] - v[k - row]) * 0.5 * iy + 0.25 * (mx[k - row] + mx[k - row + 1] + mx[k] + mx[k + 1]) * (v[k + 1] - v[k - 1]) * 0.5 * ix;
      ov[k] = ry[k] * ((sxy_[k + 1] - sxy_[k]) * ix + (syy_[k] - syy_[k - row] - ps_[k] + ps_[k - row]) * iy - conv);
    }
}

// Convection, stress and the extrapolated pressure gradient, with density and viscosity of the middle of the step.
void Solver::advance_momentum(double dt, const Rkl2& rkl) {
  const int nx = b_.nx, ny = b_.ny, row = b_.row();
  const double e = dt / dt_old_;
  for (int k = 0; k < 3 * n_; ++k) prop_mid_[k] = 0.5 * (prop[k] + prop_old_[k]);
  const double* r = prop_mid_.data();
  for (int j = 0; j <= ny; ++j)
    for (int i = 0; i <= nx; ++i) {
      const int k = b_.at(i, j);
      rf_[k] = 2 / (r[k] + r[k - 1]);
      rf_[n_ + k] = 2 / (r[k] + r[k - row]);
    }
  for (int k = 0; k < n_; ++k) ps_[k] = p[k] + e * (p[k] - p_old_[k]);
  b_.exchange_y(ps_.data(), 1);
  const double* v = &w_mid_[n_];             // total pressure p0 of the gas that comes in, static p0 where gas leaves
  if (b_.south) for (int i = 0; i < nx; ++i) { const int k = b_.at(i, 0); ps_[k - row] = (v[k] > 0 ? -back_.rho * v[k] * v[k] : 0) - ps_[k]; }
  if (b_.north) for (int i = 0; i < nx; ++i) { const int k = b_.at(i, ny); ps_[k] = (v[k] < 0 ? -back_.rho * v[k] * v[k] : 0) - ps_[k - row]; }
  b_.exchange_x(ps_.data(), 1);

  const size_t m = w.size();                 // whole arrays: the inlet velocities have rate zero and pass through the stages unchanged
  Field m0(m, 0.), m1(m, 0.), y0 = w, a = w, z(m), d(m);
  momentum_rhs(y0, m0);
  for (size_t k = 0; k < m; ++k) z[k] = y0[k] + rkl.first * dt * m0[k];
  for (int j = 2; j <= rkl.stages; ++j) {
    const Rkl2::Stage c = rkl.stage(j);
    momentum_rhs(z, m1);
    const double c2 = 1 - c.mu - c.nu;
    for (size_t k = 0; k < m; ++k) d[k] = c.mu * z[k] + c.nu * a[k] + c2 * y0[k] + dt * (c.mu_t * m1[k] + c.ga_t * m0[k]);
    std::swap(a, z);
    std::swap(z, d);
  }
  std::swap(w_old_, w);
  std::swap(w, z);
}

void Solver::project(double dt) {
  const int nx = b_.nx, ny = b_.ny, row = b_.row();
  velocity_ghosts(w);
  double *u = w.data(), *v = u + n_;
  for (int j = 0; j < ny; ++j)
    for (int i = 0; i < nx; ++i) {
      const int k = b_.at(i, j);
      div_[k] = ((u[k + 1] - u[k]) / dx_ + (v[k + row] - v[k]) / dy_ - expand_[k]) / dt;
    }
  rep_.iterations = poisson_.solve(rf_.data(), rf_.data() + n_, div_, dp_, num_.pressure_tol);
  for (int j = 0; j <= ny; ++j)
    for (int i = 0; i <= nx; ++i) {
      const int k = b_.at(i, j);
      u[k] -= dt * rf_[k] * (dp_[k] - dp_[k - 1]) / dx_;
      v[k] -= dt * rf_[n_ + k] * (dp_[k] - dp_[k - row]) / dy_;
    }
  velocity_ghosts(w);
  std::swap(p_old_, p);
  for (int k = 0; k < n_; ++k) p[k] = ps_[k] + dp_[k];
}

void Solver::finish(double dt) {
  double sum[3] = {0, 0, mass_in_}, top = 0;
  const double* hr = &rate[size_t(gas.inert) * n_];
  for (int j = 0; j < b_.ny; ++j)
    for (int i = 0; i < b_.nx; ++i) {
      const int k = b_.at(i, j);
      sum[0] += prop[k] * dx_ * dy_;
      sum[1] += hr[k] * prop[k] * dx_ * dy_;
      top = std::max(top, T[k]);
    }
  MPI_Allreduce(MPI_IN_PLACE, sum, 3, MPI_DOUBLE, MPI_SUM, b_.comm);
  MPI_Allreduce(MPI_IN_PLACE, &top, 1, MPI_DOUBLE, MPI_MAX, b_.comm);
  if (!(top < 5000)) grid::fatal("the solution is not finite, or hotter than 5000 K");
  rep_.dt = dt;
  rep_.t_max = top;
  rep_.heat = sum[1];
  rep_.mass_error = (sum[0] - mass0_ - sum[2]) / sum[0];
  if (!element_in_.empty()) {
    std::vector<double> in = element_in_;
    MPI_Allreduce(MPI_IN_PLACE, in.data(), int(in.size()), MPI_DOUBLE, MPI_SUM, b_.comm);
    const std::vector<double> now = element_mass();
    for (size_t e = 0; e < in.size(); ++e) element_error[e] = (now[e] - element0_[e] - in[e]) / sum[0];
  }
  dt_old_ = dt;
  t += dt;
  ++steps;
}

}  // namespace cf2d::flow
