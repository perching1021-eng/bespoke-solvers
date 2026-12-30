// The flow solver on several ranks against one rank, and the properties the scheme is built for (ADR-0011).
#include <mpi.h>

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <string>

#include "flow/solver.hpp"

using namespace cf2d;

namespace {

int failures = 0, world_rank = 0;

void check(bool ok, const char* what, double value) {
  if (world_rank == 0) std::printf("%s %s: %.3g\n", ok ? "ok  " : "FAIL", what, value);
  failures += !ok;
}

double all_max(double x) {
  MPI_Allreduce(MPI_IN_PLACE, &x, 1, MPI_DOUBLE, MPI_MAX, MPI_COMM_WORLD);
  return x;
}

// Density ratio 7 and a known solution: x and 1/rho from global indices, f from the difference formula, then solve for x.
void pressure(int px, int py) {              // px x py blocks; 0: the default
  const int nx = 37, ny = 26;
  const double dx = 0.02 / nx, dy = 0.02 / ny;
  grid::Block b(MPI_COMM_WORLD, nx, ny, px, py);
  auto exact = [&](int i, int j) {            // even about the x walls, odd about the outlet faces
    if (i < 0) i = 0;
    if (i >= nx) i = nx - 1;
    const double s = j < 0 || j >= ny ? -1 : 1;
    j = std::min(std::max(j, 0), ny - 1);
    return s * (std::sin(1.7 * i + 0.3 * j) + 0.01 * i * j);
  };
  auto spec_vol = [&](int i, int j) { return 1 + 6 / (1 + std::exp(4 * std::sin(0.5 * i) + std::cos(0.8 * j))); };
  grid::Field rx(b.size()), ry(b.size()), f(b.size()), x(b.size());
  for (int j = 0; j <= b.ny; ++j)
    for (int i = 0; i <= b.nx; ++i) { rx[b.at(i, j)] = spec_vol(2 * (b.x0 + i), 2 * (b.y0 + j) + 1); ry[b.at(i, j)] = spec_vol(2 * (b.x0 + i) + 1, 2 * (b.y0 + j)); }
  for (int j = 0; j < b.ny; ++j)
    for (int i = 0; i < b.nx; ++i) {
      const int k = b.at(i, j), gi = b.x0 + i, gj = b.y0 + j;
      const double c = exact(gi, gj);
      f[k] = (rx[k + 1] * (exact(gi + 1, gj) - c) - rx[k] * (c - exact(gi - 1, gj))) / (dx * dx) + (ry[k + b.row()] * (exact(gi, gj + 1) - c) - ry[k] * (c - exact(gi, gj - 1))) / (dy * dy);
    }
  flow::Pressure solver(b, dx, dy);
  const int it = solver.solve(rx.data(), ry.data(), f, x, 1e-11);
  double err = 0;
  for (int j = 0; j < b.ny; ++j)
    for (int i = 0; i < b.nx; ++i) err = std::max(err, std::fabs(x[b.at(i, j)] - exact(b.x0 + i, b.y0 + j)));
  check(all_max(err) < 1e-8, "pressure: error of a known solution at density ratio 7", all_max(err));
  check(it < 60, "pressure: iterations to 1e-11", it);
}

// All the work starts on rank 0. Afterwards no rank has much more than its share, and every row comes back changed once.
void sharing() {
  int ranks;
  MPI_Comm_size(MPI_COMM_WORLD, &ranks);
  const int n = world_rank ? 3 : 1000;
  std::vector<double> cost(n), row(2 * n);
  for (int k = 0; k < n; ++k) { cost[k] = world_rank ? 0.1 : 1 + k % 7; row[2 * k] = 1000 * world_rank + k; row[2 * k + 1] = cost[k]; }
  balance::Share s(MPI_COMM_WORLD);
  const int keep = s.plan(cost);
  std::vector<double> guest(2 * s.guests());
  s.out(row.data(), guest.data(), 2);
  double load = 0, total, wrong = 0;
  for (int k = 0; k < keep; ++k) { load += row[2 * k + 1]; row[2 * k] += 0.5; }
  for (int k = 0; k < s.guests(); ++k) { load += guest[2 * k + 1]; guest[2 * k] += 0.5; }
  s.back(guest.data(), row.data(), 2);
  for (int k = 0; k < n; ++k) wrong += row[2 * k] != 1000 * world_rank + k + 0.5;
  MPI_Allreduce(&load, &total, 1, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
  check(all_max(wrong) == 0, "sharing: rows that did not come back right", all_max(wrong));
  check(all_max(load) < 1.05 * total / ranks, "sharing: largest load over the mean", all_max(load) * ranks / total);
}

// The gas: T from h for any first guess, on both sides of the polynomials' break at 1000 K; the expansion rate against a finite difference.
void properties(const chemistry::Mechanism& m) {
  const gas::Gas g(m, m.index("N2"), 1e5);
  const int cells = 100, ns = g.species;       // more than one batch
  std::vector<double> y(ns, 0.), q(size_t(ns) * cells), dq(q.size()), q1(q.size()), T(cells), rho(cells), mu(cells), al(cells), cp(cells), out(cells), T1(cells), rho1(cells);
  std::vector<const double*> z(ns), dz(ns), z1(ns);
  const double eps = 1e-6;
  auto right = [](int k) { return 305. + 20 * k; };   // not 1000 itself: the two polynomials differ by 3 mK there
  for (int k = 0; k < cells; ++k) {
    double sum = 0;
    for (int s = 0; s < ns; ++s) sum += y[s] = 1 + std::sin(1. + 3 * s + 0.1 * k);
    for (int s = 0; s < ns; ++s) y[s] /= sum;
    const std::vector<double> one = g.scalars(y, right(k));
    for (int s = 0; s < ns; ++s) {
      const size_t o = size_t(s) * cells + k;
      q[o] = one[s];
      dq[o] = 0.1 * one[s] * std::cos(2. * s + k);
      q1[o] = q[o] + eps * dq[o];
    }
    T[k] = k % 2 ? 400. : 2500.;
  }
  for (int s = 0; s < ns; ++s) { z[s] = &q[size_t(s) * cells]; dz[s] = &dq[size_t(s) * cells]; z1[s] = &q1[size_t(s) * cells]; }
  g.state(cells, z.data(), T.data(), rho.data(), mu.data(), al.data(), cp.data());
  g.expansion(cells, dz.data(), T.data(), rho.data(), cp.data(), out.data());
  T1 = T;
  g.state(cells, z1.data(), T1.data(), rho1.data(), mu.data(), al.data(), cp.data());
  double dT = 0, de = 0, big = 0;
  for (int k = 0; k < cells; ++k) {
    dT = std::max(dT, std::fabs(T[k] - right(k)));
    de = std::max(de, std::fabs(-std::log(rho1[k] / rho[k]) / eps - out[k]));
    big = std::max(big, std::fabs(out[k]));
  }
  check(dT < 1e-6, "gas: error of T [K] from the enthalpy, bad first guess", dT);
  check(de < 1e-4 * big, "gas: expansion rate against a finite difference, over the largest", de / big);
}

flow::Problem flame(const chemistry::Mechanism& m) {
  flow::Problem p;
  for (flow::Stream* s : {&p.fuel, &p.air, &p.outlet}) s->mass_fraction.assign(m.species.size(), 0);
  p.fuel.velocity = p.air.velocity = 0.1;
  p.fuel.mass_fraction[m.index("CH4")] = 1;
  p.air.mass_fraction[m.index("O2")] = 0.23;
  p.air.mass_fraction[m.index("N2")] = 0.77;
  p.outlet.mass_fraction[m.index("N2")] = 1;
  return p;
}

}  // namespace

// The first step misses inflow, having no earlier velocities. That mass error must fall with the cell size.
void first_step(const chemistry::Mechanism& m) {
  double err[2];
  for (int k = 0; k < 2; ++k) {
    grid::Block b(MPI_COMM_WORLD, 50 << k, 20 << k);
    flow::Solver s(b, m, m.index("N2"), flame(m), flow::Numerics());
    err[k] = std::fabs(s.step(1).mass_error);
  }
  check(err[1] < 0.6 * err[0], "first step: mass error on 100x40 over that on 50x20", err[1] / err[0]);
}

int main(int argc, char** argv) {
  MPI_Init(&argc, &argv);
  MPI_Comm_rank(MPI_COMM_WORLD, &world_rank);
  if (argc != 2) grid::fatal("usage: test_flow DATA_DIR");
  int ranks;
  MPI_Comm_size(MPI_COMM_WORLD, &ranks);
  pressure(0, 0);
  if (ranks > 1) { pressure(ranks, 1); pressure(1, ranks); }   // one row of blocks, one column
  sharing();
  {
    const std::string data = argv[1];
    const chemistry::Mechanism m = chemistry::read_openfoam(data + "/one-reaction/reactions", data + "/one-reaction/thermo");
    properties(m);
    first_step(m);
    const int inert = m.index("N2"), nx = 40, ny = 20;
    flow::Numerics num;
    grid::Block split(MPI_COMM_WORLD, nx, ny), whole(MPI_COMM_SELF, nx, ny), whole2(MPI_COMM_SELF, nx, ny);
    num.elements = true;
    flow::Solver a(split, m, inert, flame(m), num), one(whole, m, inert, flame(m), num);
    auto difference = [&] {                   // of T and v, on this rank's cells
      double d = 0;
      for (int j = 0; j < split.ny; ++j)
        for (int i = 0; i < split.nx; ++i) {
          const int k = split.at(i, j), g = whole.at(split.x0 + i, split.y0 + j);
          for (const double e : {std::fabs(a.T[k] - one.T[g]) / 2000, std::fabs(a.w[split.size() + k] - one.w[whole.size() + g])})
            if (!(e <= d)) d = std::isnan(e) ? 1e300 : e;           // std::max would pass over a NaN
        }
      return all_max(d);
    };
    flow::Report last;
    auto spoil_corners = [&] {                // of q and p: they are not exchanged, so nobody may read them
      for (grid::Field* f : {&a.q, &a.p})
        for (size_t o = 0; o < f->size(); o += split.size())
          for (const int k : {split.at(-1, -1), split.at(split.nx, -1), split.at(-1, split.ny), split.at(split.nx, split.ny)}) (*f)[o + k] = std::nan("");
    };
    while (a.t < 0.05 - 1e-12) { a.step(0.05); last = one.step(0.05); spoil_corners(); }   // through the start, with gas coming back in, to ignition
    check(difference() < 1e-9, "flame at 0.05 s: this many ranks against one, T and v", difference());
    // Element shares add up to 1 in every gas and on every face, so the errors of the elements must add up to that of the mass.
    double sum = 0, apart = 0, largest = 0;
    for (size_t e = 0; e < m.elements.size(); ++e) {
      sum += one.element_error[e];
      apart = std::max(apart, std::fabs(a.element_error[e] - one.element_error[e]));
      largest = std::max(largest, std::fabs(one.element_error[e]));
    }
    check(m.elements.size() == 4 && std::fabs(sum - last.mass_error) < 1e-12, "elements, 0.05 s: sum of their errors minus the mass error", sum - last.mass_error);
    check(all_max(apart) < 1e-9, "elements, 0.05 s: this many ranks against one", all_max(apart));
    check(largest < 1e-2, "elements, 0.05 s: largest error of a total, over the mass", largest);

    // Balanced coupling: the settled flame does not depend on the time step, nor on keeping the rates that no longer change
    num.keep_rate = 1;
    flow::Solver kept(whole2, m, inert, flame(m), num);
    num.keep_cold = 16;
    flow::Solver cold(whole2, m, inert, flame(m), num);
    num.keep_cold = 1;
    num.keep_rate = 0;
    num.courant = 0.2;
    flow::Solver fine(whole2, m, inert, flame(m), num);
    flow::Report ra, rf;
    while (one.t < 0.6 - 1e-12) ra = one.step(0.6);
    while (fine.t < 0.6 - 1e-12) rf = fine.step(0.6);
    while (kept.t < 0.6 - 1e-12) kept.step(0.6);
    while (cold.t < 0.6 - 1e-12) cold.step(0.6);
    double d = 0, dk = 0, dq = 0;
    for (int j = 0; j < ny; ++j)
      for (int i = 0; i < nx; ++i) {
        const int k = whole.at(i, j);
        d = std::max(d, std::fabs(one.T[k] - fine.T[k]));
        dk = std::max(dk, std::fabs(one.T[k] - kept.T[k]));
        dq = std::max(dq, std::fabs(one.T[k] - cold.T[k]));
      }
    check(d < 0.05 && ra.t_max > 1900, "settled flame: change of T [K] when the step is halved", d);
    const double share = double(kept.work.integrated) / kept.work.cells;
    check(dk < 0.05, "settled flame: change of T [K] when rates are kept", dk);
    check(share < 0.75, "rates kept: share of the cell steps integrated", share);
    const double share_cold = double(cold.work.integrated) / cold.work.cells;
    check(dq < 0.05, "settled flame: change of T [K] when cold cells keep their rates longer", dq);
    check(share_cold < share, "rates kept longer in cold cells: share of the cell steps integrated", share_cold);
    check(std::fabs(ra.heat / 2370 - 1) < 0.02, "settled flame: heat release [W/m], against 2370 on fine meshes (OpenFOAM 2368)", ra.heat);
    check(std::fabs(ra.mass_error) < 1e-3, "mass, settled: domain against boundary fluxes, over the mass", ra.mass_error);
  }
  MPI_Allreduce(MPI_IN_PLACE, &failures, 1, MPI_INT, MPI_MAX, MPI_COMM_WORLD);
  MPI_Finalize();
  return failures != 0;
}
