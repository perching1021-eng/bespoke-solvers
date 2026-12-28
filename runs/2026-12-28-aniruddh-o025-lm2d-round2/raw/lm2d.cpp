// Prototype (O-025): 2-D low-Mach counterflow flame, one reaction, serial. Tests the pressure scheme and the balanced coupling of ADR-0011.
// Usage: lm2d OUTDIR NX NY MAXCO DTMAX SPLIT(0: exact variable-coefficient by CG, 1: constant-coefficient split) PHAT(1: p^n, 2: 2p^n-p^{n-1}) [TEND]
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <sys/stat.h>
#include <vector>
using std::vector; using std::max; using std::min;
using Q = std::array<double, 5>;  // Y_CH4, Y_O2, Y_CO2, Y_H2O, h (sensible); N2 = 1 - sum
struct Sp { double W, lo[7], hi[7]; };
static const Sp sp[5] = {
#include "thermo.inc"
};
constexpr double Ru = 8314.47, P0 = 1e5, Tstd = 298.15, Af = 5.2e16, Ta = 14906.;
static double hf[5], nuY[5], qh;  // formation enthalpy [J/kg]; change per kg CH4 burnt
static double habs(int s, double T) { const double* a = T < 1000 ? sp[s].lo : sp[s].hi; return Ru / sp[s].W * (((((a[4] / 5 * T + a[3] / 4) * T + a[2] / 3) * T + a[1] / 2) * T + a[0]) * T + a[5]); }
struct Mix { double lo[6], hi[6], h0, R; };  // cp coefficients [J/kg/K] and enthalpy constant of the mixture
static Mix mix(const Q& q) {
  Mix m{}; double y[5] = {q[0], q[1], q[2], q[3], 1 - q[0] - q[1] - q[2] - q[3]};
  for (int s = 0; s < 5; ++s) { double r = Ru / sp[s].W * y[s]; m.R += r; m.h0 += y[s] * hf[s]; for (int k = 0; k < 6; ++k) { m.lo[k] += r * sp[s].lo[k]; m.hi[k] += r * sp[s].hi[k]; } }
  return m;
}
static double hsT(const Mix& m, double T, double& cp) {
  const double* a = T < 1000 ? m.lo : m.hi;
  cp = (((a[4] * T + a[3]) * T + a[2]) * T + a[1]) * T + a[0];
  return ((((a[4] / 5 * T + a[3] / 4) * T + a[2] / 3) * T + a[1] / 2) * T + a[0]) * T + a[5] - m.h0;
}
static double Tof(const Mix& m, double h, double T) { for (int i = 0; i < 30; ++i) { double cp, f = hsT(m, T, cp) - h, d = f / cp; T = min(max(T - d, 150.), 4000.); if (std::fabs(d) < 1e-8 * T) break; } return T; }
static double muT(double T) { return 1.67212e-6 * std::sqrt(T) / (1 + 170.672 / T); }
static Q make(double a, double b, double T) { Q q{a, b, 0, 0, 0}; double cp; q[4] = hsT(mix(q), T, cp); return q; }
static double rate(const Q& q, double& T) {  // kg CH4 burnt per kg gas per s
  Mix m = mix(q); T = Tof(m, q[4], T); double rho = P0 / (m.R * T), a = rho * max(q[0], 0.) / sp[0].W, b = rho * max(q[1], 0.) / sp[1].W;
  return Af * std::exp(-Ta / T) * a * b * b * sp[0].W / rho;
}
static double chem(const Q& y, const Q& c, double dt, double T) {  // returns xi: mean chemical rate * dt; y' = c + nu*rate
  auto at = [&](double s, double x) { Q r; for (int m = 0; m < 4; ++m) r[m] = y[m] + c[m] * s + nuY[m] * x; r[4] = y[4] + c[4] * s + qh * x; return r; };
  { double T1 = T, r0 = rate(at(0, 0), T1); double T2 = T1; Q e = at(dt, 0); double r1 = rate(e, T2); double Tm = max(T1, T2) + 100, k = std::exp(-Ta / Tm + Ta / max(T1, T2)); if (max(r0, r1) * k * dt < 1e-13) return max(r0, r1) * dt * 0.5; }
  const int nsub = 32; const double g = 1 - std::sqrt(0.5), q = 1.4; double xi = 0, t = 0, h = dt * (q - 1) / (std::pow(q, nsub) - 1);
  auto solve = [&](double base, double s, double hg) {
    Q z = at(s, 0); double lo = base, hi = max(base, min(z[0], z[1] / -nuY[1])), x = lo;
    if (hg * rate(at(s, lo), T) < 1e-15) return lo;
    x = 0.5 * (lo + hi);
    for (int i = 0; i < 60 && hi - lo > 1e-14; ++i) {
      double fx = x - base - hg * rate(at(s, x), T), e = 1e-6 * (hi - lo) + 1e-16, d = (x + e - base - hg * rate(at(s, x + e), T) - fx) / e;
      (fx > 0 ? hi : lo) = x; double n = x - fx / d; n = (n > lo && n < hi) ? n : 0.5 * (lo + hi);
      if (std::fabs(n - x) < 1e-13) { x = n; break; } x = n;
    }
    return x;
  };
  for (int k = 0; k < nsub; ++k, h *= q) { double x1 = solve(xi, t + g * h, g * h), r1 = (x1 - xi) / (g * h); xi = solve(xi + (1 - g) * h * r1, t + h, g * h); t += h; }
  return xi;
}
static double bj(int j) { return j < 2 ? 1. / 3 : (j * j + j - 2.) / (2. * j * (j + 1)); }
template <class S, class F> static int rkl(S& u, double h, double ratio, F rhs) {  // RKL2, u' = rhs(u); S is a flat vector<double>
  int ns = 3; while ((ns * ns + ns - 2) / 4.0 < ratio) ns += 2;
  double w = 4. / (ns * ns + ns - 2); size_t N = u.size(); S u0 = u, M0(N), M(N), a = u, b(N), d(N);
  rhs(u0, M0); for (size_t i = 0; i < N; ++i) b[i] = u0[i] + w / 3 * h * M0[i];
  for (int j = 2; j <= ns; ++j) {
    double mu = (2. * j - 1) / j * bj(j) / bj(j - 1), nj = -(j - 1.) / j * bj(j) / bj(j - 2), mt = mu * w, gt = -(1 - bj(j - 1)) * mt;
    rhs(b, M); for (size_t i = 0; i < N; ++i) d[i] = mu * b[i] + nj * a[i] + (1 - mu - nj) * u0[i] + h * (mt * M[i] + gt * M0[i]);
    a.swap(b); b.swap(d);
  }
  u = b; return ns;
}
int main(int argc, char** argv) {
  const std::string out = argv[1]; const int nx = atoi(argv[2]), ny = atoi(argv[3]); const double maxco = atof(argv[4]), dtmax = atof(argv[5]); const int split = atoi(argv[6]), ph = atoi(argv[7]);
  const double tend = argc > 8 ? atof(argv[8]) : 0.5, dx = 0.02 / nx, dy = 0.02 / ny; const int n = nx * ny;
  auto wall0 = std::chrono::steady_clock::now();
  mkdir(out.c_str(), 0755); mkdir((out + "/system").c_str(), 0755); { FILE* f = fopen((out + "/system/blockMeshDict").c_str(), "w"); fprintf(f, "(%d %d 1)\n", nx, ny); fclose(f); }
  for (int s = 0; s < 5; ++s) hf[s] = habs(s, Tstd);
  nuY[0] = -1; nuY[1] = -2 * sp[1].W / sp[0].W; nuY[2] = sp[2].W / sp[0].W; nuY[3] = 2 * sp[3].W / sp[0].W; nuY[4] = 0;
  qh = 0; for (int s = 0; s < 4; ++s) qh -= hf[s] * nuY[s];
  const Q bf = make(1, 0, 293), ba = make(0, 0.23, 293), bo = make(0, 0, 293);
  auto C = [&](int i, int j) { return j * nx + i; }; auto U = [&](int i, int j) { return j * (nx + 1) + i; }; auto VV = [&](int i, int j) { return j * nx + i; };
  vector<Q> q(n, make(0, 0, 2000)), c(n, Q{}), Rb(n, Q{}), Ro(n, Q{});  // Ro: mean chemical rate of the previous step
  const double ptol = getenv("PTOL") ? atof(getenv("PTOL")) : 1e-9;  // exact form: relative residual of the pressure solve
  const bool ostress = !getenv("NOSTRESS");
  const double sx = getenv("SX") ? atof(getenv("SX")) : 1;  // 1: expansion rate with the chemical rate extrapolated to the end of the step
  vector<double> u((nx + 1) * ny, 0.), v(nx * (ny + 1), 0.), uo, vo, p(n, 0.), po(n, 0.), T(n, 2000.), rho(n), ga(n), mu(n), rhoo, gao, muo, S(n, 0.);
  for (int j = 0; j < ny; ++j) { u[U(0, j)] = 0.1; u[U(nx, j)] = -0.1; }
  auto props = [&] { for (int k = 0; k < n; ++k) { Mix m = mix(q[k]); T[k] = Tof(m, q[k][4], T[k]); double cp; hsT(m, T[k], cp); mu[k] = muT(T[k]); rho[k] = P0 / (m.R * T[k]); ga[k] = mu[k] * (1.32 * (cp - m.R) + 1.77 * m.R) / cp; } };
  props(); rhoo = rho; gao = ga; muo = mu;
  auto gbc = [&](const Q& b, double& g, double& m) { Mix x = mix(b); double cp; hsT(x, 293, cp); m = muT(293); g = m * (1.32 * (cp - x.R) + 1.77 * x.R) / cp; };
  double gf, ga_, go, m293; gbc(bf, gf, m293); gbc(ba, ga_, m293); gbc(bo, go, m293);
  // scalar transport: out = -u.grad(q) + div(Gamma grad q)/rho (+ src); dif = the diffusive part alone
  auto scal = [&](const double* z, double* o, const vector<double>& uu, const vector<double>& vv, const vector<double>& r, const vector<double>& g, const vector<double>& m, bool adv) {
    #define Z(i, j, s) z[5 * C(i, j) + (s)]
    for (int j = 0; j < ny; ++j) for (int i = 0; i < nx; ++i) {
      int k = C(i, j); double a = adv ? 1 : 0, uw = uu[U(i, j)], ue = uu[U(i + 1, j)], vs = vv[VV(i, j)], vn = vv[VV(i, j + 1)];
      for (int s = 0; s < 5; ++s) {
        const vector<double>& G = s < 4 ? m : g; double z0 = Z(i, j, s), fw, fe, fs, fn, dw, de, ds, dn;
        if (i) { fw = 0.5 * (z0 + Z(i - 1, j, s)); dw = 0.5 * (G[k] + G[k - 1]) * (z0 - Z(i - 1, j, s)) / dx; } else { fw = bf[s]; dw = (s < 4 ? m293 : gf) * (z0 - fw) * 2 / dx; }
        if (i < nx - 1) { fe = 0.5 * (z0 + Z(i + 1, j, s)); de = 0.5 * (G[k] + G[k + 1]) * (Z(i + 1, j, s) - z0) / dx; } else { fe = ba[s]; de = (s < 4 ? m293 : ga_) * (fe - z0) * 2 / dx; }
        if (j) { fs = 0.5 * (z0 + Z(i, j - 1, s)); ds = 0.5 * (G[k] + G[k - nx]) * (z0 - Z(i, j - 1, s)) / dy; } else { bool in = vs > 0; fs = in ? bo[s] : z0; ds = in ? (s < 4 ? m293 : go) * (z0 - fs) * 2 / dy : 0; }
        if (j < ny - 1) { fn = 0.5 * (z0 + Z(i, j + 1, s)); dn = 0.5 * (G[k] + G[k + nx]) * (Z(i, j + 1, s) - z0) / dy; } else { bool in = vn < 0; fn = in ? bo[s] : z0; dn = in ? (s < 4 ? m293 : go) * (fn - z0) * 2 / dy : 0; }
        o[5 * k + s] = ((de - dw) / dx + (dn - ds) / dy) / r[k] - a * ((ue * (fe - z0) - uw * (fw - z0)) / dx + (vn * (fn - z0) - vs * (fs - z0)) / dy) / r[k];
      }
    }
  };
  double rI[3] = {P0 / (mix(bf).R * 293), P0 / (mix(ba).R * 293), P0 / (mix(bo).R * 293)};
  auto mflux = [&](const vector<double>& uu, const vector<double>& vv, const vector<double>& r, vector<double>& mx, vector<double>& my) {  // face density = that of the mean specific volume
    mx.resize(uu.size()); my.resize(vv.size());
    for (int j = 0; j < ny; ++j) for (int i = 0; i <= nx; ++i) mx[U(i, j)] = uu[U(i, j)] * (i == 0 ? rI[0] : i == nx ? rI[1] : 2 / (1 / r[C(i, j)] + 1 / r[C(i - 1, j)]));
    for (int j = 0; j <= ny; ++j) for (int i = 0; i < nx; ++i) { double w = vv[VV(i, j)]; my[VV(i, j)] = w * (j == 0 ? (w > 0 ? rI[2] : r[C(i, 0)]) : j == ny ? (w < 0 ? rI[2] : r[C(i, ny - 1)]) : 2 / (1 / r[C(i, j)] + 1 / r[C(i, j - 1)])); }
  };
  vector<double> mxh, myh;
  // Poisson: cosine transform in x, tridiagonal in y; Neumann at x ends, p=0 on the y faces
  vector<double> ct(nx * nx); for (int k = 0; k < nx; ++k) for (int i = 0; i < nx; ++i) ct[k * nx + i] = std::cos(M_PI * k * (i + 0.5) / nx) * std::sqrt((k ? 2. : 1.) / nx);
  auto poisson = [&](const vector<double>& f, vector<double>& x) {
    vector<double> h(n, 0.), cc(ny); x.assign(n, 0.);
    for (int j = 0; j < ny; ++j) for (int k = 0; k < nx; ++k) { double s = 0; for (int i = 0; i < nx; ++i) s += ct[k * nx + i] * f[C(i, j)]; h[C(k, j)] = s; }
    for (int k = 0; k < nx; ++k) {
      double l = -std::pow(2 / dx * std::sin(M_PI * k / (2. * nx)), 2), o = 1 / (dy * dy);
      for (int j = 0; j < ny; ++j) { double b = l - (j == 0 || j == ny - 1 ? 3 : 2) * o, m = b - (j ? o * cc[j - 1] : 0); cc[j] = o / m; h[C(k, j)] = (h[C(k, j)] - (j ? o * h[C(k, j - 1)] : 0)) / m; }
      for (int j = ny - 2; j >= 0; --j) h[C(k, j)] -= cc[j] * h[C(k, j + 1)];
    }
    for (int j = 0; j < ny; ++j) for (int k = 0; k < nx; ++k) { double s = h[C(k, j)]; double* xx = &x[C(0, j)]; const double* t = &ct[k * nx]; for (int i = 0; i < nx; ++i) xx[i] += t[i] * s; }
  };
  auto rf = [&](const vector<double>& r, int i, int j, bool X) { if (X) return 0.5 * (r[C(i, j)] + r[C(i - 1, j)]); if (j == 0) return r[C(i, 0)]; if (j == ny) return r[C(i, ny - 1)]; return 0.5 * (r[C(i, j)] + r[C(i, j - 1)]); };
  auto pin = [&](double w, bool in) { return in ? -0.5 * P0 / (mix(bo).R * 293) * w * w : 0.; };
  vector<double> pbS(nx, 0.), pbN(nx, 0.);
  auto grad = [&](const vector<double>& x, int i, int j, bool X, bool bc) { if (X) return (x[C(i, j)] - x[C(i - 1, j)]) / dx; if (j == 0) return (x[C(i, 0)] - (bc ? pbS[i] : 0)) * 2 / dy; if (j == ny) return ((bc ? pbN[i] : 0) - x[C(i, ny - 1)]) * 2 / dy; return (x[C(i, j)] - x[C(i, j - 1)]) / dy; };
  auto divu = [&](int i, int j) { return (u[U(i + 1, j)] - u[U(i, j)]) / dx + (v[VV(i, j + 1)] - v[VV(i, j)]) / dy; };
  // returns sweeps; solves div((1/r) grad x) = f (split 0, CG preconditioned by the direct solver) or lap x = rho0*f (split 1)
  auto psolve = [&](const vector<double>& r, const vector<double>& f, vector<double>& x, double r0) {
    vector<double> g(n);
    if (split) { for (int k = 0; k < n; ++k) g[k] = f[k] * r0; poisson(g, x); return 1; }
    auto A = [&](const vector<double>& y, vector<double>& o) { for (int j = 0; j < ny; ++j) for (int i = 0; i < nx; ++i) { double e = i < nx - 1 ? grad(y, i + 1, j, 1, 0) / rf(r, i + 1, j, 1) : 0, w = i ? grad(y, i, j, 1, 0) / rf(r, i, j, 1) : 0; o[C(i, j)] = (e - w) / dx + (grad(y, i, j + 1, 0, 0) / rf(r, i, j + 1, 0) - grad(y, i, j, 0, 0) / rf(r, i, j, 0)) / dy; } };
    vector<double> res = f, z, d, Ad(n); x.assign(n, 0.); double rz = 0, fn = 0; for (double a : f) fn += a * a; int it = 0;
    for (; it < 60; ++it) {
      poisson(res, z); double rzn = 0; for (int k = 0; k < n; ++k) rzn += res[k] * z[k]; if (!it) d = z; else for (int k = 0; k < n; ++k) d[k] = z[k] + rzn / rz * d[k]; rz = rzn;
      A(d, Ad); double dA = 0; for (int k = 0; k < n; ++k) dA += d[k] * Ad[k]; if (dA == 0) break; double al = rz / dA, e = 0; for (int k = 0; k < n; ++k) { x[k] += al * d[k]; res[k] -= al * Ad[k]; e += res[k] * res[k]; } if (e < ptol * ptol * fn) { ++it; break; }
    }
    return it;
  };
  uo = u; vo = v; double t = 0, dt = 1e-6, dto = 1e-6, massIn = 0, mass0 = 0; for (double r : rho) mass0 += r * dx * dy;
  int step = 0, ns1 = 0, its = 0; long sumns = 0, sumit = 0; vector<double> writes = {0.01, 0.02, 0.05, 0.1, 0.2, 0.5}; size_t iw = 0;
  auto io = [&](const char* path, bool save) {   // whole state, for restarts
    FILE* f = fopen(path, save ? "wb" : "rb"); if (!f) { puts("no state"); exit(1); }
    auto one = [&](void* a, size_t b) { size_t k = save ? fwrite(a, 1, b, f) : fread(a, 1, b, f); if (k != b) { puts("short state"); exit(1); } };
    for (auto* a : {&u, &v, &uo, &vo, &p, &po, &T, &rho, &ga, &mu, &rhoo, &gao, &muo, &S}) one(a->data(), 8 * a->size());
    for (auto* a : {&q, &c, &Rb, &Ro}) one(a->data(), sizeof(Q) * a->size());
    double z[3] = {t, dt, dto}; one(z, 24); t = z[0]; dt = z[1]; dto = z[2]; int k = step; one(&k, 4); step = k; fclose(f);
  };
  const double fix = getenv("FIXDT") ? atof(getenv("FIXDT")) : 0;
  if (getenv("RESTART")) { io(getenv("RESTART"), false); while (iw < writes.size() && writes[iw] <= t + 1e-12) ++iw; }
  if (getenv("WRITES")) { writes.clear(); iw = 0; char* e = getenv("WRITES"); for (char* a = strtok(e, ","); a; a = strtok(nullptr, ",")) writes.push_back(atof(a)); }
  double tch = 0, tsc = 0, tmo = 0, tpr = 0; auto now = [&] { return std::chrono::duration<double>(std::chrono::steady_clock::now() - wall0).count(); };
  while (t < tend - 1e-12 && iw < writes.size()) {
    double co = 0, dl = 0; for (int j = 0; j < ny; ++j) for (int i = 0; i < nx; ++i) { int k = C(i, j); co = max(co, 0.5 * ((std::fabs(u[U(i, j)]) + std::fabs(u[U(i + 1, j)])) / dx + (std::fabs(v[VV(i, j)]) + std::fabs(v[VV(i, j + 1)])) / dy)); dl = max(dl, max(ga[k], 4. / 3 * mu[k]) / rho[k]); }
    if (step) dt = min({1.2 * dto, maxco / max(co, 1e-30), dtmax}); if (fix > 0) dt = fix; double left = min(writes[iw], tend) - t; int nl = max(1, (int)std::ceil(left / dt - 1e-9)); if (nl < 20) dt = left / nl;
    const double e = 0.5 * dt / dto; // extrapolation to the half step
    vector<double> uh(u.size()), vh(v.size()), rh(n), gh(n), mh(n); for (size_t k = 0; k < u.size(); ++k) uh[k] = u[k] + e * (u[k] - uo[k]); for (size_t k = 0; k < v.size(); ++k) vh[k] = v[k] + e * (v[k] - vo[k]);
    for (int k = 0; k < n; ++k) { rh[k] = max(0.5 * rho[k], rho[k] + e * (rho[k] - rhoo[k])); gh[k] = max(0.5 * ga[k], ga[k] + e * (ga[k] - gao[k])); mh[k] = max(0.5 * mu[k], mu[k] + e * (mu[k] - muo[k])); }
    mflux(uh, vh, rh, mxh, myh);
    double tt = now(); const double ratio = dt * 2 * dl * (1 / (dx * dx) + 1 / (dy * dy)) * 1.25;
    Ro = Rb;
    // chemistry with the lagged transport rate, then transport with the mean chemical rate
    for (int k = 0; k < n; ++k) { double xi = chem(q[k], c[k], dt, T[k]) / dt; for (int s = 0; s < 4; ++s) Rb[k][s] = nuY[s] * xi; Rb[k][4] = qh * xi; }
    tch += now() - tt; tt = now(); vector<double> z(5 * n); for (int k = 0; k < n; ++k) for (int s = 0; s < 5; ++s) z[5 * k + s] = q[k][s];
    ns1 = rkl(z, dt, ratio, [&](const vector<double>& a, vector<double>& o) { scal(a.data(), o.data(), mxh, myh, rh, gh, mh, true); for (int k = 0; k < n; ++k) for (int s = 0; s < 5; ++s) o[5 * k + s] += Rb[k][s]; });
    for (int k = 0; k < n; ++k) for (int s = 0; s < 5; ++s) { c[k][s] = (z[5 * k + s] - q[k][s]) / dt - Rb[k][s]; q[k][s] = z[5 * k + s]; }
    rhoo = rho; gao = ga; muo = mu; props();
    { vector<double> d(5 * n); scal(z.data(), d.data(), u, v, rho, ga, mu, false);  // expansion rate from the material derivatives at the new time
      for (int k = 0; k < n; ++k) { Mix m = mix(q[k]); double cp; hsT(m, T[k], cp); const double ex = step ? sx * dt / (dt + dto) : 0; Q Re; for (int s = 0; s < 5; ++s) Re[s] = Rb[k][s] + ex * (Rb[k][s] - Ro[k][s]); double D[5], sN = 0, W = Ru / m.R; for (int s = 0; s < 4; ++s) { D[s] = d[5 * k + s] + Re[s]; sN -= D[s]; } D[4] = sN; double dh = d[5 * k + 4] + Re[4], w = 0, hd = 0; for (int s = 0; s < 5; ++s) { w += D[s] / sp[s].W; hd += D[s] * (habs(s, T[k]) - hf[s]); } S[k] = (dh - hd) / (cp * T[k]) + W * w; } }
    tsc += now() - tt; tt = now();
    // momentum: advection, stress and the extrapolated pressure gradient, RKL2
    for (int i = 0; i < nx; ++i) { double a = vh[VV(i, 0)], b = vh[VV(i, ny)]; pbS[i] = pin(a, a > 0); pbN[i] = pin(b, b < 0); }
    vector<double> ps(n); double er = ph == 2 ? dt / dto : 0; for (int k = 0; k < n; ++k) ps[k] = p[k] + er * (p[k] - po[k]);
    vector<double> rm(n), mm(n); for (int k = 0; k < n; ++k) { rm[k] = 0.5 * (rho[k] + rhoo[k]); mm[k] = 0.5 * (mu[k] + muo[k]); }
    const size_t nu = u.size(); vector<double> w(nu + v.size()); std::copy(u.begin(), u.end(), w.begin()); std::copy(v.begin(), v.end(), w.begin() + nu); vector<double> un = u, vn = v;
    vector<double> txx(n), tyy(n), txy((nx + 1) * (ny + 1));
    rkl(w, dt, ratio, [&](const vector<double>& a, vector<double>& o) {
      const double *A = a.data(), *B = a.data() + nu; std::fill(o.begin(), o.end(), 0.);
      auto gu = [&](int i, int j) { if (j < 0) return vh[VV(min(max(i, 0), nx - 1), 0)] > 0 ? -A[U(i, 0)] : A[U(i, 0)]; if (j >= ny) return vh[VV(min(max(i, 0), nx - 1), ny)] < 0 ? -A[U(i, ny - 1)] : A[U(i, ny - 1)]; return A[U(i, j)]; };
      auto gv = [&](int i, int j) { return i < 0 ? -B[VV(0, j)] : i >= nx ? -B[VV(nx - 1, j)] : B[VV(i, j)]; };
      for (int j = 0; j < ny; ++j) for (int i = 0; i < nx; ++i) { int k = C(i, j); double ux = (A[U(i + 1, j)] - A[U(i, j)]) / dx, vy = (B[VV(i, j + 1)] - B[VV(i, j)]) / dy, dv = 2. / 3 * (ux + vy); txx[k] = mm[k] * (2 * ux - dv); tyy[k] = mm[k] * (2 * vy - dv); }
      for (int j = 0; j <= ny; ++j) for (int i = 0; i <= nx; ++i) { int i0 = max(i - 1, 0), i1 = min(i, nx - 1), j0 = max(j - 1, 0), j1 = min(j, ny - 1); double mc = (i == 0 || i == nx) ? m293 : 0.25 * (mm[C(i0, j0)] + mm[C(i1, j0)] + mm[C(i0, j1)] + mm[C(i1, j1)]); txy[j * (nx + 1) + i] = mc * ((gu(i, j) - gu(i, j - 1)) / dy + (gv(i, j) - gv(i - 1, j)) / dx); }
      for (int j = 0; j < ny; ++j) for (int i = 1; i < nx; ++i) {
        double r = rf(rm, i, j, 1), a0 = mxh[U(i, j)] / r, b0 = 0.25 * (myh[VV(i - 1, j)] + myh[VV(i, j)] + myh[VV(i - 1, j + 1)] + myh[VV(i, j + 1)]) / r;
        o[U(i, j)] = -a0 * (A[U(i + 1, j)] - A[U(i - 1, j)]) / (2 * dx) - b0 * (gu(i, j + 1) - gu(i, j - 1)) / (2 * dy) + ((txx[C(i, j)] - txx[C(i - 1, j)]) / dx + (txy[(j + 1) * (nx + 1) + i] - txy[j * (nx + 1) + i]) / dy - grad(ps, i, j, 1, 1)) / r; }
      for (int j = 0; j <= ny; ++j) for (int i = 0; i < nx; ++i) {
        double r = rf(rm, i, j, 0), b0 = myh[VV(i, j)] / r; int jm = max(j - 1, 0), jp = min(j, ny - 1); double a0 = 0.25 * (mxh[U(i, jm)] + mxh[U(i + 1, jm)] + mxh[U(i, jp)] + mxh[U(i + 1, jp)]) / r;
        double vS = j ? B[VV(i, j - 1)] : B[VV(i, 0)], vN = j < ny ? B[VV(i, j + 1)] : B[VV(i, ny)], ty = 0;
        if (j && j < ny) ty = (tyy[C(i, j)] - tyy[C(i, j - 1)]) / dy;
        else if (ostress) {  // outlet: dv/dy = 0 on the face as in reactingFoam, so the stress there is -2/3 mu du/dx; half a cell to the next centre
          const double to = -2. / 3 * mm[C(i, jm)] * (A[U(i + 1, jm)] - A[U(i, jm)]) / dx; ty = (j ? to - tyy[C(i, ny - 1)] : tyy[C(i, 0)] - to) * 2 / dy; }
        o[nu + VV(i, j)] = -a0 * (gv(i + 1, j) - gv(i - 1, j)) / (2 * dx) - b0 * (vN - vS) / ((j && j < ny ? 2 : 1) * dy) + ((txy[j * (nx + 1) + i + 1] - txy[j * (nx + 1) + i]) / dx + ty - grad(ps, i, j, 0, 1)) / r; }
    });
    std::copy(w.begin(), w.begin() + nu, u.begin()); std::copy(w.begin() + nu, w.end(), v.begin()); uo = un; vo = vn; tmo += now() - tt; tt = now();
    vector<double> f(n), x; double r0 = 1e9; for (double r : rm) r0 = min(r0, r); for (int j = 0; j < ny; ++j) for (int i = 0; i < nx; ++i) f[C(i, j)] = (divu(i, j) - S[C(i, j)]) / dt;
    its = psolve(rm, f, x, r0);
    for (int j = 0; j < ny; ++j) for (int i = 1; i < nx; ++i) u[U(i, j)] -= dt * grad(x, i, j, 1, 0) / (split ? r0 : rf(rm, i, j, 1));
    for (int j = 0; j <= ny; ++j) for (int i = 0; i < nx; ++i) v[VV(i, j)] -= dt * grad(x, i, j, 0, 0) / (split ? r0 : rf(rm, i, j, 0));
    po = p; for (int k = 0; k < n; ++k) p[k] = ps[k] + x[k];
    tpr += now() - tt; t += dt; dto = dt; ++step; sumns += ns1; sumit += its;
    double fl = 0; for (int j = 0; j < ny; ++j) fl += (mxh[U(0, j)] - mxh[U(nx, j)]) * dy; for (int i = 0; i < nx; ++i) fl += (myh[VV(i, 0)] - myh[VV(i, ny)]) * dx; massIn += fl * dt;
    double Tm = 0, um = 0, pm = 0, ymin = 0, ma = 0, hr = 0; for (int k = 0; k < n; ++k) { Tm = max(Tm, T[k]); pm = max(pm, std::fabs(p[k])); ma += rho[k] * dx * dy; hr += Rb[k][4] * rho[k] * dx * dy; for (int s = 0; s < 4; ++s) ymin = min(ymin, q[k][s]); } for (double a : u) um = max(um, std::fabs(a)); for (double a : v) um = max(um, std::fabs(a));
    bool wr = t > writes[iw] - 1e-12; if (step < 6 || step % 100 == 0 || wr || !(um < 50)) { printf("%d t %.6g dt %.3g Tmax %.2f Umax %.4g pmax %.3g ymin %.1e Q %.2f mass-err %.2e stages %d its %d\n", step, t, dt, Tm, um, pm, ymin, hr, (ma - mass0 - massIn) / ma, ns1, its); fflush(stdout); }
    if (!(um < 50)) { printf("BLOWUP\n"); return 2; }
    if (wr) {
      char b[32]; snprintf(b, sizeof b, "/%g", writes[iw]); std::string d = out + b; mkdir(d.c_str(), 0755); const char* nm[] = {"CH4", "O2", "CO2", "H2O", "T", "Qdot"};
      for (int s = 0; s < 6; ++s) { FILE* g = fopen((d + "/" + nm[s]).c_str(), "w"); fprintf(g, "internalField   nonuniform List<scalar>\n%d\n(\n", n); for (int k = 0; k < n; ++k) fprintf(g, "%.12g\n", s < 4 ? q[k][s] : s == 4 ? T[k] : Rb[k][4] * rho[k]); fprintf(g, ")\n;\n"); fclose(g); }
      if (getenv("DUMP")) io((d + "/state.bin").c_str(), true);
      FILE* g = fopen((d + "/U").c_str(), "w"); fprintf(g, "internalField   nonuniform List<vector>\n%d\n(\n", n); for (int j = 0; j < ny; ++j) for (int i = 0; i < nx; ++i) fprintf(g, "(%.12g %.12g 0)\n", 0.5 * (u[U(i, j)] + u[U(i + 1, j)]), 0.5 * (v[VV(i, j)] + v[VV(i, j + 1)])); fprintf(g, ")\n;\n"); fclose(g); ++iw;
    }
  }
  printf("END steps %d wall %.1f s: chemistry %.1f scalars %.1f momentum %.1f pressure %.1f; mean stages %.1f its %.1f\n", step, now(), tch, tsc, tmo, tpr, (double)sumns / step, (double)sumit / step);
}
