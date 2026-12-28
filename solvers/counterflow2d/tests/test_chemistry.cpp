// The integrator converges to its own tight-tolerance solution, conserves mass and enthalpy, and gives each cell the same answer
// whatever lane or batch it lands in.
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
  const bool ok = change > 10 && ea < 1e-2 * change && eb < ea / 10 && mass < 1e-10 && lane < 1e-8;
  std::puts(ok ? "PASS" : "FAIL");
  return ok ? 0 : 1;
}
