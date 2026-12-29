// The integrator converges to its own tight-tolerance solution, conserves the elements, and gives each cell the same answer
// whatever lane or batch it lands in. At constant pressure it also conserves enthalpy, follows a source, and rests where source and
// chemistry balance.
#include <cmath>
#include <cstdio>
#include <string>
#include <vector>

#include "chemistry/integrator.hpp"

using namespace cf2d::chemistry;

int main(int, char** argv) {
  const std::string d = argv[1];
  const Mechanism m = read_openfoam(d + "/reactions", d + "/thermo");
  const Integrator in(m);
  const int cells = 11, neq = 4;                          // 11: not a multiple of any lane count
  auto run = [&](double rel) {
    std::vector<double> y, h(cells, 0.0);
    for (int k = 0; k < cells; ++k) {
      const double T = 1500 + 150 * k, c = 1e5 / (kR * T);
      for (double v : {0.15 * c, 0.05 * c, 0.8 * c, T}) y.push_back(v);
    }
    Tolerance tol;
    tol.rel = rel; tol.abs_c = 1e-10 * rel; tol.abs_t = 1e-2 * rel;
    Stats s;
    in.advance(cells, 1e-4, y.data(), h.data(), tol, s);
    return y;
  };
  const auto ref = run(1e-9), a = run(1e-3), b = run(1e-5);
  double ea = 0, eb = 0, mass = 0, change = 0;
  for (int k = 0; k < cells; ++k) {
    const double T0 = 1500 + 150 * k, c = 1e5 / (kR * T0);
    ea = std::max(ea, std::fabs(a[k * neq + 3] - ref[k * neq + 3]));
    eb = std::max(eb, std::fabs(b[k * neq + 3] - ref[k * neq + 3]));
    change = std::max(change, std::fabs(ref[k * neq + 3] - T0));
    const double before = 2 * 0.15 * c + 0.05 * c, after = 2 * b[k * neq] + b[k * neq + 1];
    mass = std::max(mass, std::fabs(after / before - 1));
  }
  std::vector<double> one(ref.begin(), ref.begin() + neq), h1(1, 0.0);  // cell 0 alone against cell 0 in the batch
  { const double c = 1e5 / (kR * 1500); one = {0.15 * c, 0.05 * c, 0.8 * c, 1500}; }
  Tolerance tol; tol.rel = 1e-5; tol.abs_c = 1e-15; tol.abs_t = 1e-7;
  Stats s;
  in.advance(1, 1e-4, one.data(), h1.data(), tol, s);
  const double lane = std::fabs(one[3] - b[3]);
  std::printf("T change %.3g K; error %.2e K at 1e-3, %.2e K at 1e-5; H atoms %.1e; lane dependence %.1e K\n", change, ea, eb, mass, lane);
  bool ok = change > 10 && ea < 1e-2 * change && eb < ea / 10 && mass < 1e-10 && lane < 1e-8;

  // Constant pressure, n in kmol/kg. The enthalpy per mass [J/kg] must stay put without a source and grow by dt * source with one.
  auto enthalpy = [&](const double* q) {
    double H = 0;
    for (int i = 0; i < 3; ++i) {
      const Janaf& a = m.thermo[i];
      const double t = q[3], *c = t >= a.t_common ? a.hi : a.lo;
      H += q[i] * kR * (t * (c[0] + t * (c[1] / 2 + t * (c[2] / 3 + t * (c[3] / 4 + t * c[4] / 5)))) + c[5]);
    }
    return H;
  };
  const double dt = 1e-4, N = 1.0 / 15.0;
  const std::vector<double> src = {0.02 * N / dt, 0.03 * N / dt, -0.05 * N / dt, 2e5 / dt};
  auto cp_run = [&](double rel, bool with, double dtt, std::vector<double> y, int stages = 4) {
    std::vector<double> h(1, 0.0);
    Tolerance tl; tl.rel = rel; tl.abs_c = 1e-12 * rel; tl.abs_t = 1e-2 * rel; tl.stages = stages;
    Stats st;
    in.advance_constant_pressure(1, dtt, 1e5, y.data(), with ? src.data() : nullptr, h.data(), tl, st);
    return y;
  };
  const std::vector<double> y0 = {0.15 * N, 0.05 * N, 0.8 * N, 1800};
  const double H0 = enthalpy(y0.data());
  const auto p9 = cp_run(1e-9, false, dt, y0), s9 = cp_run(1e-9, true, dt, y0), s3 = cp_run(1e-3, true, dt, y0), s5 = cp_run(1e-5, true, dt, y0);
  const double eh = std::fabs(enthalpy(p9.data()) - H0), es = std::fabs(enthalpy(s9.data()) - H0 - 2e5);
  const double atoms = std::fabs((2 * s5[0] + s5[1]) / (2 * y0[0] + y0[1] + dt * (2 * src[0] + src[1])) - 1);
  const double c3 = std::fabs(s3[3] - s9[3]), c5 = std::fabs(s5[3] - s9[3]);
  // Balance: at y0 the source that cancels the chemistry keeps the state at rest. The mean rate over a tiny step stands in for the chemistry.
  const double tiny = 1e-12;
  const auto t9 = cp_run(1e-9, false, tiny, y0);
  std::vector<double> bal(4, 0.0), q = y0, hb(1, 0.0);
  for (int i = 0; i < 3; ++i) bal[i] = -(t9[i] - y0[i]) / tiny;
  Stats sb;
  in.advance_constant_pressure(1, 1e-5, 1e5, q.data(), bal.data(), hb.data(), tol, sb);
  const double moved = std::fabs(cp_run(1e-6, false, 1e-5, y0)[3] - y0[3]), rest = std::fabs(q[3] - y0[3]);
  std::printf("constant pressure: T %.1f -> %.1f K; enthalpy error %.1e, with source %.1e J/kg; H atoms %.1e; T error %.1e K at 1e-3, %.1e at 1e-5; "
              "balanced cell moves %.1e K (unbalanced %.1f)\n", y0[3], p9[3], eh, es, atoms, c3, c5, rest, moved);
  ok = ok && std::fabs(p9[3] - y0[3]) > 10 && eh < 1 && es < 1 && atoms < 1e-10 && c5 < c3 / 10 && c3 < 1 && rest < 1e-3 * moved;
  // The two-stage scheme goes to the same answer, and conserves atoms and enthalpy as well
  const auto w3 = cp_run(1e-3, true, dt, y0, 2), w5 = cp_run(1e-5, true, dt, y0, 2), w7 = cp_run(1e-7, true, dt, y0, 2);
  const double d3 = std::fabs(w3[3] - s9[3]), d5 = std::fabs(w5[3] - s9[3]), d7 = std::fabs(w7[3] - s9[3]);
  const double atoms2 = std::fabs((2 * w5[0] + w5[1]) / (2 * y0[0] + y0[1] + dt * (2 * src[0] + src[1])) - 1), h2 = std::fabs(enthalpy(w7.data()) - H0 - 2e5);
  std::printf("two stages: T error %.1e K at 1e-3, %.1e at 1e-5, %.1e at 1e-7; H atoms %.1e; enthalpy error %.1e J/kg\n", d3, d5, d7, atoms2, h2);
  ok = ok && d3 < 1 && d5 < d3 / 10 && d7 < d5 / 10 && atoms2 < 1e-10 && h2 < 10;
  // Kept matrices: the second flow step uses those of the first; where the error test fails, the answer is that of a run without them
  {
    const double dk = 1e-12;
    auto rows = [&](double hotter) {
      std::vector<double> y;
      for (int k = 0; k < cells; ++k) for (double v : {0.15 * N, 0.05 * N, 0.8 * N, 1500 + 50. * k + hotter}) y.push_back(v);
      return y;
    };
    std::vector<int> id(cells);                            // rows need not be in the order of the cells
    for (int k = 0; k < cells; ++k) id[k] = (k * 4) % cells;
    Kept keep;
    keep.resize(cells, in.entries());
    Tolerance tl; tl.rel = 1e-3; tl.abs_c = 1e-8; tl.abs_t = 1e-2; tl.stages = 2;
    auto step = [&](std::vector<double> y, const Tolerance& tt, Kept* with, Stats& st) {
      std::vector<double> h(cells, dk);
      in.advance_constant_pressure(cells, dk, 1e5, y.data(), nullptr, h.data(), tt, st, nullptr, with, id.data());
      return y;
    };
    Tolerance tight; tight.rel = 1e-9; tight.abs_c = 1e-15; tight.abs_t = 1e-6;
    Stats s0, s1, s2, s3, sr;
    step(rows(0), tl, &keep, s0);
    const auto used = step(rows(1), tl, &keep, s1), exact = step(rows(1), tight, nullptr, sr);
    double err = 0, h_atoms = 0, same = 0, moves = 0;
    for (int k = 0; k < cells; ++k) {
      err = std::max(err, std::fabs(used[k * neq + 3] - exact[k * neq + 3]));
      moves = std::max(moves, std::fabs(exact[k * neq + 3] - (1501 + 50. * k)));
      h_atoms = std::max(h_atoms, std::fabs((2 * used[k * neq] + used[k * neq + 1]) / (0.35 * N) - 1));
    }
    const auto fell = step(rows(800), tight, &keep, s2), plain = step(rows(800), tight, nullptr, s3);
    for (size_t k = 0; k < fell.size(); ++k) same = std::max(same, std::fabs(fell[k] - plain[k]));
    std::printf("kept matrices: %ld made, %ld used, T moves %.1e K, error %.1e K, H atoms %.1e; at a tight tolerance %ld of them fail, then the difference is %.1e\n",
                s0.steps, s1.kept, moves, err, h_atoms, s2.kept_failed, same);
    ok = ok && s0.kept == 0 && s0.steps == cells && s1.kept == cells && err < 0.1 * moves && h_atoms < 1e-9 && s2.kept_failed == cells && same == 0;
  }
  std::puts(ok ? "PASS" : "FAIL");
  return ok ? 0 : 1;
}
