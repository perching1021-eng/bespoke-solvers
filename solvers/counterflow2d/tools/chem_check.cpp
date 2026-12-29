// Checks and work-precision data for the chemistry integrator (O-024).
//   chem_check REACTIONS THERMO ignition SENK_OUT              constant-pressure GRI ignition against CHEMKIN's senk.out
//   chem_check REACTIONS THERMO states FILE DT STRIDE [REL[,ABS[,STAGES]] ...]  every STRIDE-th cell of FILE; error against a 1e-8 reference, time per cell
//   chem_check REACTIONS THERMO rates FILE STRIDE              prints T, then c and dc/dt per species, for tools/cantera_rates.py
//   chem_check REACTIONS THERMO balance FILE DT STRIDE REL MIX   constant pressure with a source, for tools/cantera_balance.py: per cell
//                                                             n and T before, the source (mixing with the next cell at MIX [1/s]), n and T after
//   chem_check REACTIONS THERMO balanced FILE STRIDE [REL[,ABS[,STAGES]] ...]   the same table for FILE = chemistry.txt from counterflow2d save_chemistry=1
// FILE (from cases/counterflow2d/openfoam/chemStates): "cells species", then per cell: rho T, Y before, Y after OpenFOAM's solve.
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <sstream>
#include <numeric>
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

// Where the time went (in a build with CF2D_CHEM_PROFILE), and which cells took the steps
template <class Temperature>
static void print_split(const Stats& s, const vector<int>& cost, Temperature t_of) {
  const int cells = static_cast<int>(cost.size());
  double sum = 0;
  for (double x : s.seconds) sum += x;
  if (sum > 0)
    std::printf("  parts %% (us/cell %.2f): constants %.1f, rates with Jacobian %.1f, rates %.1f, LU %.1f, solves %.1f, rest %.1f\n", 1e6 * sum / cells,
                100 * s.seconds[0] / sum, 100 * s.seconds[1] / sum, 100 * s.seconds[2] / sum, 100 * s.seconds[3] / sum, 100 * s.seconds[4] / sum, 100 * s.seconds[5] / sum);
  std::printf("  start T [K]: cells %%, steps %%, steps/cell:");
  const double edge[] = {0, 400, 800, 1200, 1600, 1e9};
  for (int b = 0; b < 5; ++b) {
    long k = 0, st = 0;
    for (int c = 0; c < cells; ++c) if (t_of(c) >= edge[b] && t_of(c) < edge[b + 1]) { ++k; st += cost[c]; }
    std::printf("  >%g: %.1f, %.1f, %.1f", edge[b], 100.0 * k / cells, 100.0 * st / s.steps, k ? double(st) / k : 0.0);
  }
  std::puts("");
}

static const char* kHeader = "| rel tol | error | us/cell (best of 5) | steps/cell | rejected % | idle lanes % | max steps |";
static void print_row(const char* rel, double e, double best, const Stats& s, const vector<int>& cost) {
  std::printf("| %s | %.2e | %.2f | %.2f | %.1f | %.1f | %d |\n", rel, e, 1e6 * best / cost.size(), double(s.steps) / cost.size(),
              100.0 * s.rejected / (s.steps + s.rejected), 100.0 * (1 - double(s.steps + s.rejected) / s.lane_steps), *std::max_element(cost.begin(), cost.end()));
}

// Which species make the error: the largest rms errors (each over the cells, relative to that species' scale), and the largest one among the
// species that the accuracy gate reads (ADR-0010). rms[i] < 0: species i is not counted.
static void print_species(const Mechanism& m, const vector<double>& rms) {
  vector<int> by(rms.size());
  std::iota(by.begin(), by.end(), 0);
  std::sort(by.begin(), by.end(), [&](int a, int b) { return rms[a] > rms[b]; });
  std::printf("  largest species errors:");
  for (int k = 0; k < 6; ++k) std::printf(" %s %.1e", m.species[by[k]].c_str(), rms[by[k]]);
  double gated = 0;
  for (const char* g : {"CH4", "O2", "CO2", "H2O", "CO", "OH"})
    for (size_t i = 0; i < rms.size(); ++i) if (m.species[i] == g) gated = std::max(gated, rms[i]);
  std::printf("; largest of the gated ones %.1e\n", gated);
}

// A setting: REL[,abs[,stages]], where abs 0 means the caller's rule for this REL
template <class Rule>
static Tolerance setting(const char* a, Rule rule) {
  double v[3] = {0, 0, 4};
  if (a[std::strspn(a, "0123456789.eE+-,")]) { std::printf("not a setting: %s\n", a); std::exit(1); }
  std::sscanf(a, "%lf,%lf,%lf", v, v + 1, v + 2);
  Tolerance tol = rule(v[0]);
  if (v[1] > 0) tol.abs_c = v[1];
  tol.stages = static_cast<int>(v[2]);
  return tol;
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
  auto rule = [](double rel) { Tolerance tol; tol.rel = rel; tol.abs_c = 1e-12 * std::min(1.0, rel / 1e-3); tol.abs_t = std::max(1e-7, 1e-1 * rel); return tol; };
  auto run = [&](const Tolerance& tol, vector<double>& h, Stats& s, vector<int>* cost) {
    vector<double> y = y0;
    in.advance(cells, dt, y.data(), h.data(), tol, s, cost ? cost->data() : nullptr);
    return frac(y);
  };
  vector<double> h(cells, 0.0);
  Stats sr;
  const auto ref = run(rule(1e-8), h, sr, nullptr);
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
  auto by_species = [&](const vector<double>& Y) {
    vector<double> e(n, -1.0);
    for (int i = 0; i < n; ++i) if (scale[i] > 1e-12) {
      double s = 0;
      for (int c = 0; c < cells; ++c) { const double d = (Y[c * n + i] - ref[c * n + i]) / scale[i]; s += d * d; }
      e[i] = std::sqrt(s / cells);
    }
    return e;
  };
  const auto r7 = run(rule(1e-7), h = vector<double>(cells, 0.0), sr, nullptr);
  std::printf("cells %d, dt %g s; reference uncertainty (1e-7 against 1e-8): %.1e; OpenFOAM's result in the file: error %.2e\n", cells, dt, error(r7), error(Yof));
  print_species(m, by_species(Yof));
  std::puts(kHeader);
  for (int a = 3; a < argc; ++a) {
    vector<double> h1(cells, 0.0);
    Stats warm; vector<int> cost(cells);
    run(setting(argv[a], rule), h1, warm, nullptr);           // first pass finds each cell's step size, as in a running solver
    double best = 1e30, e = 0; Stats s; vector<double> es;
    for (int r = 0; r < 5; ++r) {
      vector<double> h2 = h1; s = Stats{};
      const auto t0 = std::chrono::steady_clock::now();
      const auto Y = run(setting(argv[a], rule), h2, s, &cost);
      best = std::min(best, std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count());
      e = error(Y); es = by_species(Y);
    }
    print_row(argv[a], e, best, s, cost);
    print_species(m, es);
    print_split(s, cost, [&](int c) { return y0[c * neq + n]; });
  }
  return 0;
}

// The flow solver's own calls, saved with save_chemistry = 1. Error: as in states(), of each species' mean rate over the step.
static int balanced(const Mechanism& m, const Integrator& in, int argc, char** argv) {
  std::ifstream f(argv[0]);
  int all, neq;
  double dt, p;
  f >> all >> neq >> dt >> p;
  const int stride = std::atoi(argv[1]), cells = (all + stride - 1) / stride, n = neq - 1;
  if (!f || n != static_cast<int>(m.species.size())) { std::puts("bad file"); return 1; }
  vector<double> y0(size_t(cells) * neq), s0(y0.size()), h0(cells);
  for (int k = 0; k < all; ++k) {
    const size_t c = k / stride;
    for (vector<double>* v : {&y0, &s0}) for (int i = 0; i < neq; ++i) f >> (*v)[c * neq + i];
    f >> h0[c];
  }
  if (!f) { std::puts("short file"); return 1; }
  auto rule = [](double rel) { Tolerance tol; tol.rel = rel; tol.abs_c = 1e-10 * std::min(1.0, rel / 1e-3); tol.abs_t = std::min(rel, 1e-3); return tol; };
  auto run = [&](const Tolerance& tol, Stats& s, vector<int>& cost, double& sec) {
    vector<double> y = y0, h = h0;
    const auto t0 = std::chrono::steady_clock::now();
    in.advance_constant_pressure(cells, dt, p, y.data(), s0.data(), h.data(), tol, s, cost.data());
    sec = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    for (size_t i = 0; i < y.size(); ++i) y[i] = (y[i] - y0[i]) / dt - s0[i];
    return y;
  };
  Stats sr; vector<int> cost(cells); double sec;
  const auto ref = run(rule(1e-8), sr, cost, sec);
  vector<double> scale(n, 0.0);
  for (int c = 0; c < cells; ++c) for (int i = 0; i < n; ++i) scale[i] = std::max(scale[i], std::fabs(ref[c * neq + i]));
  auto error = [&](const vector<double>& r) {
    double s = 0;
    for (int c = 0; c < cells; ++c) {
      double e = 0;
      for (int i = 0; i < n; ++i) if (scale[i] * m.weight[i] * dt > 1e-12) e = std::max(e, std::fabs(r[c * neq + i] - ref[c * neq + i]) / scale[i]);
      s += e * e;
    }
    return std::sqrt(s / cells);
  };
  auto by_species = [&](const vector<double>& r) {
    vector<double> e(n, -1.0);
    for (int i = 0; i < n; ++i) if (scale[i] * m.weight[i] * dt > 1e-12) {
      double s = 0;
      for (int c = 0; c < cells; ++c) { const double d = (r[c * neq + i] - ref[c * neq + i]) / scale[i]; s += d * d; }
      e[i] = std::sqrt(s / cells);
    }
    return e;
  };
  std::printf("cells %d of %d, dt %g s; reference uncertainty (1e-7 against 1e-8): %.1e\n", cells, all, dt, error(run(rule(1e-7), sr, cost, sec)));
  std::puts(kHeader);
  for (int a = 2; a < argc; ++a) {
    double best = 1e30, e = 0; Stats s; vector<double> es;
    for (int r = 0; r < 5; ++r) { s = Stats{}; const auto y = run(setting(argv[a], rule), s, cost, sec); e = error(y); es = by_species(y); best = std::min(best, sec); }
    print_row(argv[a], e, best, s, cost);
    print_species(m, es);
    print_split(s, cost, [&](int c) { return y0[size_t(c) * neq + n]; });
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

// The kernel takes 1/Kc as a product of one factor per species, s = Pstd/(R T) exp(-g/RT). This follows its order of multiplication over a range of
// temperatures, records the extreme sizes on the way and compares the reverse rate constant with the one from the sum of ln Kc.
static int factors(const Mechanism& m) {
  const int n = static_cast<int>(m.species.size());
  bool ok = true;
  std::puts("| T [K] | log10 of the factors | of the pair ratios | of kr on the way | largest relative difference of kr | reactions |");
  for (const double T : {200., 250., 293., 400., 1000., 2000., 3500., 4000.}) {
    vector<double> ln(n), s(n);
    for (int i = 0; i < n; ++i) {
      const Janaf& a = m.thermo[i];
      const double* c = T >= a.t_common ? a.hi : a.lo;
      const double h = c[0] + T * (c[1] / 2 + T * (c[2] / 3 + T * (c[3] / 4 + T * c[4] / 5))) + c[5] / T;
      const double e = c[0] * std::log(T) + T * (c[1] + T * (c[2] / 2 + T * (c[3] / 3 + T * c[4] / 4))) + c[6];
      ln[i] = std::log(kPstd / (kR * T)) - h + e;
      s[i] = std::exp(ln[i]);
    }
    double lo[3] = {1e9, 1e9, 1e9}, hi[3] = {-1e9, -1e9, -1e9}, worst = 0;
    auto see = [&](int k, double x) { const double l = std::log10(x); lo[k] = std::min(lo[k], l); hi[k] = std::max(hi[k], l); ok = ok && std::isnormal(x); };
    for (const double x : s) { see(0, x); see(0, 1 / x); }
    int count = 0;
    for (const Reaction& r : m.reactions) {
      if (!r.reversible) continue;
      ++count;
      const double lkf = r.k.ln_a + r.k.beta * std::log(T) - r.k.ta / T;
      double kr = std::exp(lkf), sum = lkf;
      for (const int i : r.lhs) sum += ln[i];
      for (const int i : r.rhs) sum -= ln[i];
      for (size_t k = 0; k < 3; ++k) {
        const double pair = (k < r.lhs.size() ? s[r.lhs[k]] : 1.0) * (k < r.rhs.size() ? 1 / s[r.rhs[k]] : 1.0);
        see(1, pair);
        kr *= pair;
        see(2, kr);
      }
      worst = std::max(worst, std::fabs(kr / std::exp(sum) - 1));
    }
    ok = ok && worst < 1e-10;
    std::printf("| %.0f | %.0f .. %.0f | %.0f .. %.0f | %.0f .. %.0f | %.1e | %d |\n", T, lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], worst, count);
  }
  std::puts(ok ? "PASS: every number on the way is a normal double (1e-308 .. 1e308)" : "FAIL");
  return ok ? 0 : 1;
}

int main(int argc, char** argv) {
  std::setvbuf(stdout, nullptr, _IOLBF, 0);
  if (argc < 5) { std::puts("usage: chem_check REACTIONS THERMO ignition SENK_OUT | states FILE DT STRIDE [REL[,ABS[,STAGES]] ...] | balanced FILE STRIDE [REL[,ABS[,STAGES]] ...] | factors -"); return 1; }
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
  if (std::string(argv[3]) == "factors") return factors(m);
  if (std::string(argv[3]) == "ignition") return ignition(m, in, argv[4]);
  if (std::string(argv[3]) == "balanced") return argc > 6 ? balanced(m, in, argc - 4, argv + 4) : 1;
  return argc > 6 ? states(m, in, argc - 4, argv + 4) : 1;
}
