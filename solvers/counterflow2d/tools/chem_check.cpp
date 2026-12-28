// Checks and work-precision data for the chemistry integrator (O-024).
//   chem_check REACTIONS THERMO ignition SENK_OUT              constant-pressure GRI ignition against CHEMKIN's senk.out
//   chem_check REACTIONS THERMO states FILE DT STRIDE [REL ...]  every STRIDE-th cell of FILE; error against a 1e-8 reference, time per cell
//   chem_check REACTIONS THERMO rates FILE STRIDE              prints T, then c and dc/dt per species, for tools/cantera_rates.py
//   chem_check REACTIONS THERMO balance FILE DT STRIDE REL MIX   constant pressure with a source, for tools/cantera_balance.py: per cell
//                                                             n and T before, the source (mixing with the next cell at MIX [1/s]), n and T after
// FILE (from cases/counterflow2d/openfoam/chemStates): "cells species", then per cell: rho T, Y before, Y after OpenFOAM's solve.
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>

#include "chemistry/integrator.hpp"

using namespace cf2d::chemistry;
using std::vector;

static int ignition(const Mechanism& m, const Integrator& in, const char* senk) {
  vector<std::pair<double, double>> ck;                   // " Time (sec) =  t  T (K) =  T"
  std::ifstream f(senk);
  for (std::string line; std::getline(f, line);) {
    if (line.rfind(" Time (sec)", 0) != 0) continue;
    std::istringstream s(line);
    std::string w; double t, T;
    s >> w >> w >> w >> t >> w >> w >> w >> T;
    ck.emplace_back(t, T);
  }
  const int n = static_cast<int>(m.species.size());
  const double p = 13.5 * 101325.0;
  vector<double> x(n, 0.0), y(n + 1);
  x[m.index("CH4")] = 0.5 / 5.26; x[m.index("O2")] = 1.0 / 5.26; x[m.index("N2")] = 3.76 / 5.26;
  double T = 1000, h = 1e-7, t = 0;
  Tolerance tol; tol.rel = 1e-8; tol.abs_c = 1e-17; tol.abs_t = 1e-6;
  Stats st;
  size_t k = 0;
  double tig = 0, tig_ck = 0, dT = 0, T_old = T;
  double best = 0, best_ck = 0;
  for (size_t i = 1; i < ck.size(); ++i) {
    const double r = (ck[i].second - ck[i - 1].second) / std::max(ck[i].first - ck[i - 1].first, 1e-30);
    if (r > best_ck) { best_ck = r; tig_ck = 0.5 * (ck[i].first + ck[i - 1].first); }
  }
  const double dt = 1e-6;                                 // short calls only to locate the peak of dT/dt
  double w = 0;
  for (int i = 0; i < n; ++i) w += x[i] * m.weight[i];
  for (int i = 0; i < n; ++i) y[i] = x[i] / w;            // kmol/kg
  y[n] = T;
  const vector<double> start = y;
  while (k < ck.size() && t < ck.back().first) {
    in.advance_constant_pressure(1, dt, p, y.data(), nullptr, &h, tol, st);
    T = y[n]; t += dt;
    if ((T - T_old) / dt > best) { best = (T - T_old) / dt; tig = t - 0.5 * dt; }
    T_old = T;
    while (k < ck.size() && ck[k].first <= t) { if (ck[k].first < 0.9 * tig_ck) dT = std::max(dT, std::fabs(T - ck[k].second)); ++k; }
  }
  std::printf("ignition (max dT/dt): ours %.6e s, CHEMKIN %.6e s (%zu points), difference %.3f %%\n", tig, tig_ck, ck.size(), 100 * (tig / tig_ck - 1));
  std::printf("max |T - T_CHEMKIN| before 0.9 t_ign: %.3f K; end T: ours %.2f K, CHEMKIN %.2f K; steps %ld\n", dT, T, ck.back().second, st.steps);
  for (double rel : {1e-2, 1e-4, 1e-6}) {                 // one call from the start to 1.02 t_ign, across the whole ignition
    vector<double> a = start, b = start;
    double ha = 0, hb = 0;
    Tolerance ta; ta.rel = rel; ta.abs_c = 1e-12 * std::min(1.0, rel / 1e-3); ta.abs_t = std::max(1e-7, 1e-1 * rel);
    Stats sa, sb;
    in.advance_constant_pressure(1, 1.02 * tig, p, a.data(), nullptr, &ha, ta, sa);
    in.advance_constant_pressure(1, 1.02 * tig, p, b.data(), nullptr, &hb, tol, sb);
    std::printf("one call to 1.02 t_ign at rel %g: T %.3f K, %.3e from rel 1e-8; %ld steps, %ld rejected\n", rel, a[n], a[n] - b[n], sa.steps, sa.rejected);
  }
  return 0;
}

static int states(const Mechanism& m, const Integrator& in, int argc, char** argv) {
  const double dt = std::atof(argv[1]);
  const int stride = std::atoi(argv[2]);
  std::ifstream f(argv[0]);
  int all, n;
  f >> all >> n;
  const int cells = (all + stride - 1) / stride;
  if (!f || n != static_cast<int>(m.species.size())) { std::puts("bad states file"); return 1; }
  const int neq = n + 1;
  vector<double> rho(cells), y0(cells * neq), Y0(cells * n), Yof(cells * n);
  for (int k = 0; k < all; ++k) {
    const int c = k / stride;                             // the last cell of each group of STRIDE overwrites the others
    f >> rho[c] >> y0[c * neq + n];
    for (int i = 0; i < n; ++i) { f >> Y0[c * n + i]; y0[c * neq + i] = rho[c] * Y0[c * n + i] / m.weight[i]; }
    for (int i = 0; i < n; ++i) f >> Yof[c * n + i];
  }
  if (!f) { std::puts("short states file"); return 1; }
  auto frac = [&](const vector<double>& y) {
    vector<double> Y(cells * n);
    for (int c = 0; c < cells; ++c) for (int i = 0; i < n; ++i) Y[c * n + i] = y[c * neq + i] * m.weight[i] / rho[c];
    return Y;
  };
  auto run = [&](double rel, vector<double>& h, Stats& s, vector<int>* cost) {
    Tolerance tol; tol.rel = rel; tol.abs_c = 1e-12 * std::min(1.0, rel / 1e-3); tol.abs_t = std::max(1e-7, 1e-1 * rel);
    vector<double> y = y0;
    in.advance(cells, dt, y.data(), h.data(), tol, s, cost ? cost->data() : nullptr);
    return frac(y);
  };
  vector<double> h(cells, 0.0);
  Stats sr;
  const auto ref = run(1e-8, h, sr, nullptr);
  vector<double> scale(n, 0.0);                           // per species: its largest change in any cell
  for (int c = 0; c < cells; ++c) for (int i = 0; i < n; ++i) scale[i] = std::max(scale[i], std::fabs(ref[c * n + i] - Y0[c * n + i]));
  auto error = [&](const vector<double>& Y) {             // rms over cells of the worst species' error, relative to that scale
    double s = 0;
    for (int c = 0; c < cells; ++c) {
      double e = 0;
      for (int i = 0; i < n; ++i) if (scale[i] > 1e-12) e = std::max(e, std::fabs(Y[c * n + i] - ref[c * n + i]) / scale[i]);
      s += e * e;
    }
    return std::sqrt(s / cells);
  };
  const auto r7 = run(1e-7, h = vector<double>(cells, 0.0), sr, nullptr);
  std::printf("cells %d, dt %g s; reference uncertainty (1e-7 against 1e-8): %.1e; OpenFOAM's result in the file: error %.2e\n", cells, dt, error(r7), error(Yof));
  std::puts("| rel tol | error | us/cell (best of 5) | steps/cell | rejected % | idle lanes % | max steps |");
  for (int a = 3; a < argc; ++a) {
    vector<double> h1(cells, 0.0);
    Stats warm; vector<int> cost(cells);
    run(std::atof(argv[a]), h1, warm, nullptr);           // first pass finds each cell's step size, as in a running solver
    double best = 1e30, e = 0; Stats s;
    for (int r = 0; r < 5; ++r) {
      vector<double> h2 = h1; s = Stats{};
      const auto t0 = std::chrono::steady_clock::now();
      const auto Y = run(std::atof(argv[a]), h2, s, &cost);
      best = std::min(best, std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count());
      e = error(Y);
    }
    std::printf("| %s | %.2e | %.2f | %.2f | %.1f | %.1f | %d |\n", argv[a], e, 1e6 * best / cells, double(s.steps) / cells,
                100.0 * s.rejected / (s.steps + s.rejected), 100.0 * (1 - double(s.steps + s.rejected) / s.lane_steps), *std::max_element(cost.begin(), cost.end()));
  }
  return 0;
}

static int rates(const Mechanism& m, const Integrator& in, const char* file, int stride) {
  std::ifstream f(file);
  int all, n;
  f >> all >> n;
  vector<double> y(n + 1), d(n + 1);
  for (int k = 0; k < all; ++k) {
    double rho, v;
    f >> rho >> y[n];
    for (int i = 0; i < n; ++i) { f >> v; y[i] = rho * v / m.weight[i]; }
    for (int i = 0; i < n; ++i) f >> v;
    if (k % stride) continue;
    in.rhs(y.data(), d.data());
    std::printf("%.16g", y[n]);
    for (int i = 0; i < n; ++i) std::printf(" %.16g", y[i]);
    for (int i = 0; i < n; ++i) std::printf(" %.16g", d[i]);
    std::printf("\n");
  }
  return 0;
}

static int balance(const Mechanism& m, const Integrator& in, char** a) {
  std::ifstream f(a[0]);
  const double dt = std::atof(a[1]), rel = std::atof(a[3]), mix = std::atof(a[4]);
  const int stride = std::atoi(a[2]);
  int all, n;
  f >> all >> n;
  const int neq = n + 1;
  vector<double> y(all * neq), H(all, 0.0);
  for (int k = 0; k < all; ++k) {
    double v;
    f >> v >> y[k * neq + n];
    for (int i = 0; i < n; ++i) { f >> v; y[k * neq + i] = v / m.weight[i]; }
    for (int i = 0; i < n; ++i) f >> v;
    const double t = y[k * neq + n];
    for (int i = 0; i < n; ++i) {
      const Janaf& th = m.thermo[i];
      const double* c = t >= th.t_common ? th.hi : th.lo;
      H[k] += y[k * neq + i] * kR * (t * (c[0] + t * (c[1] / 2 + t * (c[2] / 3 + t * (c[3] / 4 + t * c[4] / 5)))) + c[5]);
    }
  }
  if (!f) { std::puts("short states file"); return 1; }
  vector<double> y0, src;
  for (int k = 0; k < all; k += stride) {
    const int o = k + 1 < all ? k + 1 : k - 1;
    for (int i = 0; i < neq; ++i) y0.push_back(y[k * neq + i]);
    for (int i = 0; i < n; ++i) src.push_back(mix * (y[o * neq + i] - y[k * neq + i]));
    src.push_back(mix * (H[o] - H[k]));
  }
  const int cells = static_cast<int>(y0.size()) / neq;
  vector<double> y1 = y0, h(cells, 0.0);
  Tolerance tol; tol.rel = rel; tol.abs_c = 1e-12 * std::min(1.0, rel / 1e-3); tol.abs_t = std::max(1e-7, 1e-1 * rel);
  Stats st;
  in.advance_constant_pressure(cells, dt, 1e5, y1.data(), src.data(), h.data(), tol, st);
  for (int c = 0; c < cells; ++c) {
    for (const vector<double>* v : {&y0, &src, &y1}) for (int i = 0; i < neq; ++i) std::printf("%.16g ", (*v)[c * neq + i]);
    std::printf("\n");
  }
  std::fprintf(stderr, "rel %g: %.2f steps/cell, %ld rejected\n", rel, double(st.steps) / cells, st.rejected);
  return 0;
}

int main(int argc, char** argv) {
  std::setvbuf(stdout, nullptr, _IOLBF, 0);
  if (argc < 5) { std::puts("usage: chem_check REACTIONS THERMO ignition SENK_OUT | states FILE DT STRIDE [REL ...]"); return 1; }
  const Mechanism m = read_openfoam(argv[1], argv[2]);
  const Integrator in(m);
  if (std::string(argv[3]) == "rates" && argc == 6) {
    std::puts([&] { std::string h; for (const auto& x : m.species) h += x + " "; return h; }().c_str());
    return rates(m, in, argv[4], std::atoi(argv[5]));
  }
  if (std::string(argv[3]) == "balance" && argc == 9) {
    std::puts([&] { std::string h; for (const auto& x : m.species) h += x + " "; return h; }().c_str());
    return balance(m, in, argv + 4);
  }
  std::printf("%zu species, %zu reactions\n", m.species.size(), m.reactions.size());
  if (std::string(argv[3]) == "ignition") return ignition(m, in, argv[4]);
  return argc > 6 ? states(m, in, argc - 4, argv + 4) : 1;
}
