// 1-D unsteady counterflow flame in the density-weighted coordinate (rho*mu constant), one-step CH4 chemistry: splitting error against dt (O-025).
// phi_t + w(eta) phi_eta = D phi_etaeta + omega/rho, constant pressure. Usage: split1d SCHEME DT NCELL OUT   SCHEME: lie | strang | bal1 | bal2 | balrkl (bal2 with explicit RKL2 transport; unstable) | lagrkl | lagcn (balancing term = mean transport rate of the previous step) | srcrkl | srccn (as lag, but transport starts from y_n with the mean chemical rate as its source)
// lie = what reactingFoam does (chemistry over dt from the current state, mean rate as a source, implicit Euler transport).
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <string>
#include <vector>
using V = std::array<double, 3>;  // Y_CH4, Y_O2, T
constexpr double P = 1e5, Ru = 8314.46, W = 28.0, cp = 1400., WF = 16.04, WO = 32.0, Q = 50.0e6;  // J per kg CH4
constexpr V nu = {-1.0, -2 * WO / WF, Q / cp};                                                     // per unit mass of CH4 burnt
static double rate(const V& y) {                                                                   // d(xi)/dt [1/s], xi = kg CH4 burnt per kg gas
  double T = std::max(y[2], 200.), rho = P * W / (Ru * T), a = std::max(y[0], 0.) / WF, b = std::max(y[1], 0.) / WO;
  return 5.2e16 * std::exp(-14906. / T) * rho * rho * a * b * b * WF;
}
static V chem(V y, const V& c, double dt, int nsub) {  // y' = c + nu*rate(y): a scalar ODE in xi, SDIRK2 on geometric substeps
  double g = 1 - std::sqrt(0.5), xi = 0, t = 0, q = 1.3, h = dt * (q - 1) / (std::pow(q, nsub) - 1);
  auto at = [&](double s, double x) { return V{y[0] + c[0] * s + nu[0] * x, y[1] + c[1] * s + nu[1] * x, y[2] + c[2] * s + nu[2] * x}; };
  auto solve = [&](double base, double s, double hg) {  // x = base + hg*rate(at(s,x)); the root is bracketed
    double lo = base, hi = std::max(base, std::min(y[0] + c[0] * s, (y[1] + c[1] * s) / -nu[1])), x = lo;
    if (hg * rate(at(s, lo)) < 1e-15) return lo;
    auto f = [&](double z) { return z - base - hg * rate(at(s, z)); };
    x = 0.5 * (lo + hi);
    for (int i = 0; i < 60 && hi - lo > 1e-14; ++i) {
      double fx = f(x), e = 1e-7 * (hi - lo) + 1e-16, d = (f(x + e) - fx) / e;
      (fx > 0 ? hi : lo) = x;
      double n = x - fx / d;
      n = (n > lo && n < hi) ? n : 0.5 * (lo + hi);
      if (std::fabs(n - x) < 1e-13) { x = n; break; }
      x = n;
    }
    return x;
  };
  for (int k = 0; k < nsub; ++k, h *= q) {
    double x1 = solve(xi, t + g * h, g * h), r1 = (x1 - xi) / (g * h);
    xi = solve(xi + (1 - g) * h * r1, t + h, g * h);
    t += h;
  }
  return at(dt, xi);
}
int main(int argc, char** argv) {
  const std::string s = argv[1];
  const double dt0 = atof(argv[2]), L = 0.008, D = 1.4e-5, w0 = 0.0655, w1 = -0.119;
  const int n = atoi(argv[3]);
  const double dx = L / n;
  const V bl = {1, 0, 293}, br = {0, 0.23, 293};
  std::vector<V> y(n, V{0, 0, 2000}), z(n), c(n, V{}), r(n);
  std::vector<double> A(n), B(n), C(n), cc(n);
  auto op = [&](const std::vector<V>& u, std::vector<V>& out) {  // transport operator
    for (int i = 0; i < n; ++i) {
      double w = w0 + (w1 - w0) * (i + 0.5) / n;
      for (int m = 0; m < 3; ++m) {
        double a = i ? u[i - 1][m] : 2 * bl[m] - u[i][m], b = i < n - 1 ? u[i + 1][m] : 2 * br[m] - u[i][m];
        out[i][m] = -w * (b - a) / (2 * dx) + D * (a - 2 * u[i][m] + b) / (dx * dx);
      }
    }
  };
  auto implicit = [&](std::vector<V>& u, double h) {  // (1 - h*T) u_new = u
    for (int i = 0; i < n; ++i) {
      double w = w0 + (w1 - w0) * (i + 0.5) / n, a = h * (D / (dx * dx) + w / (2 * dx)), b = h * (D / (dx * dx) - w / (2 * dx));
      A[i] = -a; C[i] = -b; B[i] = 1 + 2 * h * D / (dx * dx);
      if (i == 0) { B[i] += a; for (int m = 0; m < 3; ++m) u[i][m] += 2 * a * bl[m]; A[i] = 0; }
      if (i == n - 1) { B[i] += b; for (int m = 0; m < 3; ++m) u[i][m] += 2 * b * br[m]; C[i] = 0; }
    }
    for (int i = 0; i < n; ++i) {
      double q = B[i] - (i ? A[i] * cc[i - 1] : 0);
      cc[i] = C[i] / q;
      for (int m = 0; m < 3; ++m) u[i][m] = (u[i][m] - (i ? A[i] * u[i - 1][m] : 0)) / q;
    }
    for (int i = n - 2; i >= 0; --i) for (int m = 0; m < 3; ++m) u[i][m] -= cc[i] * u[i + 1][m];
  };
  auto rkl = [&](std::vector<V>& u, const std::vector<V>& src, double h) {  // u' = T(u) - src, RKL2 (Meyer, Balsara & Aslam 2014), stages from the diffusion limit
    double ratio = h / (0.9 * dx * dx / (2 * D));
    int ns = 3; while ((ns * ns + ns - 2) / 4.0 < ratio) ns += 2;
    auto bj = [](int j) { return j < 2 ? 1. / 3 : (j * j + j - 2.) / (2. * j * (j + 1)); };
    double w = 4. / (ns * ns + ns - 2);
    std::vector<V> u0 = u, M0(n), M(n), a(n), b(n), d(n);
    auto rhs = [&](const std::vector<V>& q, std::vector<V>& o) { op(q, o); for (int i = 0; i < n; ++i) for (int m = 0; m < 3; ++m) o[i][m] -= src[i][m]; };
    rhs(u0, M0); a = u0;
    for (int i = 0; i < n; ++i) for (int m = 0; m < 3; ++m) b[i][m] = u0[i][m] + w / 3 * h * M0[i][m];
    for (int j = 2; j <= ns; ++j) {
      double mu = (2. * j - 1) / j * bj(j) / bj(j - 1), nj = -(j - 1.) / j * bj(j) / bj(j - 2), mt = mu * w, gt = -(1 - bj(j - 1)) * mt;
      rhs(b, M);
      for (int i = 0; i < n; ++i) for (int m = 0; m < 3; ++m) d[i][m] = mu * b[i][m] + nj * a[i][m] + (1 - mu - nj) * u0[i][m] + h * (mt * M[i][m] + gt * M0[i][m]);
      a.swap(b); b.swap(d);
    }
    u = b;
  };
  const double out[] = {0.01, 0.02, 0.05, 0.1, 0.2, 0.5};
  const int nsub = dt0 > 2e-5 ? 48 : 28;
  FILE* f = fopen(argv[4], "w");
  double t = 0;
  for (double te : out) {
    int ns = std::max(1, (int)std::lround((te - t) / dt0));
    double dt = (te - t) / ns, burn = 0;
    for (int k = 0; k < ns; ++k) {
      if (s == "lie") {
        for (auto& v : y) v = chem(v, V{}, dt, nsub);
        implicit(y, dt);
      } else if (s == "strang") {
        for (auto& v : y) v = chem(v, V{}, dt / 2, nsub);
        op(y, r); for (int i = 0; i < n; ++i) for (int m = 0; m < 3; ++m) y[i][m] += 0.5 * dt * r[i][m];
        implicit(y, dt / 2);
        for (auto& v : y) v = chem(v, V{}, dt / 2, nsub);
      } else if (s == "srcrkl" || s == "srccn") {
        for (int i = 0; i < n; ++i) { V q = chem(y[i], c[i], dt, nsub); z[i] = y[i]; for (int m = 0; m < 3; ++m) r[i][m] = c[i][m] - (q[m] - y[i][m]) / dt; }  // r = -mean chemical rate
        if (s == "srcrkl") rkl(y, r, dt);
        else { std::vector<V> o(n); op(y, o); for (int i = 0; i < n; ++i) for (int m = 0; m < 3; ++m) y[i][m] += dt * (0.5 * o[i][m] - r[i][m]); implicit(y, dt / 2); }
        for (int i = 0; i < n; ++i) for (int m = 0; m < 3; ++m) c[i][m] = (y[i][m] - z[i][m]) / dt + r[i][m];
      } else if (s == "lagrkl" || s == "lagcn") {
        for (int i = 0; i < n; ++i) z[i] = y[i] = chem(y[i], c[i], dt, nsub);
        if (s == "lagrkl") rkl(y, c, dt);
        else { op(y, r); for (int i = 0; i < n; ++i) for (int m = 0; m < 3; ++m) y[i][m] += dt * (0.5 * r[i][m] - c[i][m]); implicit(y, dt / 2); }
        for (int i = 0; i < n; ++i) for (int m = 0; m < 3; ++m) c[i][m] += (y[i][m] - z[i][m]) / dt;
      } else {  // balanced: chemistry sees the transport rate at t_n; the transport step then replaces it by the implicit one
        op(y, c);
        for (int i = 0; i < n; ++i) y[i] = chem(y[i], c[i], dt, nsub);
        if (s == "balrkl") rkl(y, c, dt);
        else if (s == "bal1") { for (int i = 0; i < n; ++i) for (int m = 0; m < 3; ++m) y[i][m] -= dt * c[i][m]; implicit(y, dt); }
        else { for (int i = 0; i < n; ++i) for (int m = 0; m < 3; ++m) y[i][m] -= 0.5 * dt * c[i][m]; implicit(y, dt / 2); }
      }
    }
    t = te;
    for (auto& v : y) burn += rate(v) * dx;
    fprintf(f, "T %g %.10g\n", te, burn * Q);
    for (auto& v : y) fprintf(f, "%.12g %.12g %.12g\n", v[0], v[1], v[2]);
  }
  fclose(f);
}
