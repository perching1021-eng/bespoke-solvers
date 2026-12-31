#include "chemistry/integrator.hpp"

#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <set>

#include "chemistry/simd_math.hpp"

#ifndef CF2D_LANES
#if defined(__AVX512F__)
#define CF2D_LANES 8
#elif defined(__AVX__)
#define CF2D_LANES 4
#else
#define CF2D_LANES 2
#endif
#endif
#define LANES _Pragma("omp simd") for (int l = 0; l < W; ++l)

namespace cf2d::chemistry {
namespace {

// The matrix of the W-method (Jacobian, LU) and the solves with it: the order in time does not need them exact. In 32 bits a batch holds two vectors of
// doubles, so that the matrix fills whole vectors of floats.
#ifdef CF2D_CHEM_MATRIX64
using Real = double;
constexpr int W = CF2D_LANES;
#else
using Real = float;
constexpr int W = 2 * CF2D_LANES;
#endif
constexpr int kMaxEq = 256;                              // species + 1; bounds the stack work rows
struct alignas(8 * W) Vec {
  double v[W];
  double& operator[](int l) { return v[l]; }
  double operator[](int l) const { return v[l]; }
};

struct alignas(sizeof(Real) * W) Mat {
  Real v[W];
  Real& operator[](int l) { return v[l]; }
  Real operator[](int l) const { return v[l]; }
};
// Values too small to matter in the matrix become zero: 32-bit products of two of them would leave the normal range, which is slow on some machines.
constexpr bool kFlush = sizeof(Real) < sizeof(double);
inline Real real(double x, double least) { return static_cast<Real>(kFlush && std::fabs(x) < least ? 0.0 : x); }
constexpr double kLeastC = 1e-15, kLeastK = 1e-8, kLeastRate = 1e-25;   // kmol/m^3; rate constants; rates and right-hand sides
constexpr Real kLeastLu = Real(1e-18);                   // multipliers and entries of L and U, whose diagonal is above 1e3 1/s
inline Real keep(Real x) { return kFlush && std::fabs(x) < kLeastLu ? Real(0) : x; }

#ifdef CF2D_CHEM_PROFILE
struct Clock {                                           // adds the time since the last lap to `sum`
  std::chrono::steady_clock::time_point last = std::chrono::steady_clock::now();
  void lap(double& sum) { const auto t = std::chrono::steady_clock::now(); sum += std::chrono::duration<double>(t - last).count(); last = t; }
};
#else
struct Clock { void lap(double&) {} };
#endif

// A W-method: k_i = h f(y + sum alpha_ij k_j) + h A sum gamma_ij k_j, for any matrix A near the Jacobian. The usual change of variables
// u = Gamma k removes the matrix-vector products: a = alpha Gamma^-1, c = I/gamma - Gamma^-1.
struct Scheme {
  int stages = 0, order = 0;                             // order: of the embedded result, for the step control
  double gamma = 0, a[4][4] = {}, c[4][4] = {}, m[4] = {}, e[4] = {};
  Scheme(int n, int embedded, double g, const double (*alpha)[4], const double (*gam)[4], const double* b, const double* bhat) : stages(n), order(embedded), gamma(g) {
    double inv[4][4] = {};
    for (int j = 0; j < n; ++j)
      for (int i = j; i < n; ++i) {
        double s = i == j ? 1.0 : 0.0;
        for (int k = j; k < i; ++k) s -= gam[i][k] * inv[k][j];
        inv[i][j] = s / g;
      }
    for (int i = 0; i < n; ++i)
      for (int j = 0; j < n; ++j) {
        for (int k = 0; k < n; ++k) a[i][j] += alpha[i][k] * inv[k][j];
        c[i][j] = (i == j ? 1.0 / g : 0.0) - inv[i][j];
        m[j] += b[i] * inv[i][j];
        e[j] += (b[i] - bhat[i]) * inv[i][j];
      }
  }
};

// ROS34PW2 (Rang & Angermann, BIT 45, 2005): order 3, stiffly accurate, embedded order 2.
Scheme ros34pw2() {
  constexpr double g = 4.3586652150845900e-01;
  constexpr double alpha[4][4] = {{0, 0, 0, 0},
                                  {8.7173304301691801e-01, 0, 0, 0},
                                  {8.4457060015369423e-01, -1.1299064236484185e-01, 0, 0},
                                  {0, 0, 1, 0}};
  constexpr double gam[4][4] = {{g, 0, 0, 0},
                                {-8.7173304301691801e-01, g, 0, 0},
                                {-9.0338057013044082e-01, 5.4180672388095326e-02, g, 0},
                                {2.4212380706095346e-01, -1.2232505839045147e+00, 5.4526025533510214e-01, g}};
  constexpr double b[4] = {2.4212380706095346e-01, -1.2232505839045147e+00, 1.5452602553351020e+00, g};
  constexpr double bhat[4] = {3.7810903145819369e-01, -9.6042292212423178e-02, 0.5, 2.1793326075422950e-01};
  return Scheme(4, 2, g, alpha, gam, b, bhat);
}

// ROS2 (Verwer, Spee, Blom & Hundsdorfer, SIAM J. Sci. Comput. 20, 1999): order 2, L-stable, embedded order 1.
Scheme ros2() {
  constexpr double g = 1 - 0.70710678118654752440;
  constexpr double alpha[4][4] = {{0}, {1, 0, 0, 0}, {0}, {0}}, gam[4][4] = {{g, 0, 0, 0}, {-2 * g, g, 0, 0}, {0}, {0}};
  constexpr double b[4] = {0.5, 0.5, 0, 0}, bhat[4] = {1, 0, 0, 0};
  return Scheme(2, 1, g, alpha, gam, b, bhat);
}

}  // namespace

struct Integrator::Tables {
  struct Term { int to; double nu; };                     // add nu * (reaction's value) to species or slot "to"
  struct Rxn {                                           // ranges into the flat lists below; reactions are sorted by kind
    int in[6];                                           // reactants [0..2], products [3..5]; unused = the constant one
    int net, net_end;                                    // terms: species
    int jac[7];                                          // slots: d/dT, then d/dc for each of the six; jac[k]..jac[k+1]
    bool reversible;
    int m, k0;                                           // rows of the third-body sum and the low-pressure rate; -1 = none
    double dn, troe[4];
  };
  struct Exceptions { int begin, end; };                 // third-body efficiencies other than 1, as (species, efficiency - 1)
  int n = 0, neq = 0, nnz = 0;
  std::vector<Janaf> th;
  std::vector<Rxn> rx;
  std::vector<Arrhenius> arr;                            // one per reaction, then the low-pressure limits
  std::vector<Term> net, jac_t, exc;
  std::vector<Exceptions> body;
  std::vector<int> diag, row_of, col_of;                 // per slot, in the original numbering
  std::vector<int> t_row_slot, t_col_slot;               // slots (T, j) and (i, T)
  std::vector<int> order;                                // elimination position -> variable
  std::vector<int> row, piv;                             // slots of position k's row: [row[k], row[k+1]), diagonal at piv[k]
  std::vector<std::uint16_t> col;                        // per slot: elimination position of its column, ascending in a row
  Scheme four = ros34pw2(), two = ros2();

  explicit Tables(const Mechanism& m);

  struct Work {
    std::vector<Vec> h, cp, dcp, c, k, m, n;              // per species: h/RT, cp/R, d(cp/R)/dT; n: c/rho
    std::vector<Mat> j, c32, h32, ct;                     // Jacobian slots; c and h for the Jacobian
    std::vector<Vec> s, si;                               // per species: Pstd/(R T) exp(-g/RT) and its inverse; the last one is 1
    Clock clock;
    double constants = 0;
  };
  Work work() const;
  // p > 0: y is n, T at constant pressure p, and src (may be null) is added; p = 0: y is c, T at fixed density.
  void rates(const Vec* y, Vec* f, Work& w, bool jac, double p = 0, const Vec* src = nullptr) const;
  void factor(Mat* a) const;
  void solve(const Mat* a, Vec* b) const;
};

Integrator::Tables::Tables(const Mechanism& m) : n(static_cast<int>(m.species.size())), neq(n + 1), th(m.thermo) {
  if (neq > kMaxEq) { std::fprintf(stderr, "chemistry: more than %d species\n", kMaxEq - 1); std::exit(1); }
  std::vector<std::set<int>> p(neq);
  for (int i = 0; i < neq; ++i) { p[i].insert(i); p[i].insert(n); p[n].insert(i); }
  std::vector<const Reaction*> sorted;
  for (RateKind kind : {RateKind::arrhenius, RateKind::third_body, RateKind::lindemann, RateKind::troe})
    for (const Reaction& r : m.reactions) if (r.kind == kind) sorted.push_back(&r);
  for (const Reaction* r : sorted) arr.push_back(r->k);
  for (const Reaction* rp : sorted) {
    const Reaction& r = *rp;
    Rxn q{};
    if (r.lhs.size() > 3 || r.rhs.size() > 3) { std::fprintf(stderr, "chemistry: more than 3 molecules on one side\n"); std::exit(1); }
    std::fill(q.in, q.in + 6, n);
    std::copy(r.lhs.begin(), r.lhs.end(), q.in);
    std::copy(r.rhs.begin(), r.rhs.end(), q.in + 3);
    std::copy(r.troe, r.troe + 4, q.troe);
    q.dn = static_cast<double>(r.rhs.size()) - static_cast<double>(r.lhs.size());
    q.reversible = r.reversible;
    q.m = q.k0 = -1;
    if (r.kind != RateKind::arrhenius) {
      q.m = static_cast<int>(body.size());
      const int b = static_cast<int>(exc.size());
      for (int i = 0; i < n; ++i) if (r.efficiency[i] != 1.0) exc.push_back({i, r.efficiency[i] - 1.0});
      body.push_back({b, static_cast<int>(exc.size())});
    }
    if (r.kind == RateKind::lindemann || r.kind == RateKind::troe) { q.k0 = static_cast<int>(arr.size()); arr.push_back(r.k0); }
    std::vector<double> nu(n, 0.0);
    for (int i : r.lhs) nu[i] -= 1;
    for (int i : r.rhs) nu[i] += 1;
    q.net = static_cast<int>(net.size());
    for (int i = 0; i < n; ++i) if (nu[i] != 0) net.push_back({i, nu[i]});
    q.net_end = static_cast<int>(net.size());
    for (int t = q.net; t < q.net_end; ++t) {
      for (int j : r.lhs) p[net[t].to].insert(j);
      if (r.reversible) for (int j : r.rhs) p[net[t].to].insert(j);
    }
    rx.push_back(q);
  }

  // Markowitz ordering with T last, then symbolic elimination: p becomes the pattern of L + U.
  std::vector<bool> done(neq, false);
  for (int k = 0; k < neq; ++k) {
    int best = n;
    long cost = -1;
    for (int v = 0; v < n; ++v) {
      if (done[v]) continue;
      long nr = 0, nc = 0;
      for (int i = 0; i < neq; ++i)
        if (!done[i]) { nc += p[i].count(v); nr += p[v].count(i); }
      const long c = (nr - 1) * (nc - 1);
      if (cost < 0 || c < cost) { cost = c; best = v; }
    }
    done[best] = true;
    order.push_back(best);
    for (int i = 0; i < neq; ++i)
      if (!done[i] && p[i].count(best))
        for (int j : p[best]) if (!done[j]) p[i].insert(j);
  }
  std::vector<int> slot(neq * neq, -1);
  for (int k = 0; k < neq; ++k) {                         // slots are numbered in elimination order, so factor and solve read forward
    const int i = order[k];
    row.push_back(nnz);
    for (int c = 0; c < neq; ++c) {
      const int j = order[c];
      if (!p[i].count(j)) continue;
      if (c == k) piv.push_back(nnz);
      slot[i * neq + j] = nnz++;
      row_of.push_back(i); col_of.push_back(j); col.push_back(static_cast<std::uint16_t>(c));
    }
  }
  row.push_back(nnz);
  for (int i = 0; i < neq; ++i) { diag.push_back(slot[i * neq + i]); t_row_slot.push_back(slot[n * neq + i]); t_col_slot.push_back(slot[i * neq + n]); }
  for (Rxn& q : rx)
    for (int k = 0; k < 7; ++k) {                         // k = 0: d/dT; k = 1..6: d/d(concentration of in[k - 1])
      q.jac[k] = static_cast<int>(jac_t.size());
      const int col = k == 0 ? n : q.in[k - 1];
      if (k > 0 && (col == n || (k > 3 && !q.reversible))) continue;
      for (int t = q.net; t < q.net_end; ++t) jac_t.push_back({slot[net[t].to * neq + col], k > 3 ? -net[t].nu : net[t].nu});
    }
  jac_t.push_back({0, 0.0});                              // so that jac[k + 1] of the last reaction can be read as its end
}

Integrator::Tables::Work Integrator::Tables::work() const {
  Work w;
  w.h.resize(n); w.cp.resize(n); w.dcp.resize(n); w.c.resize(n + 1);
  w.s.resize(n + 1); w.si.resize(n + 1); w.k.resize(arr.size()); w.m.resize(body.size()); w.j.resize(nnz); w.n.resize(n); w.ct.resize(n); w.c32.resize(n + 1); w.h32.resize(n);
  LANES w.c32[n][l] = 1;
  LANES w.c[n][l] = w.s[n][l] = w.si[n][l] = 1.0;
  return w;
}

void Integrator::Tables::rates(const Vec* y, Vec* f, Work& w, bool jac, double p, const Vec* src) const {
  const double lpr = std::log(kPstd / kR);
  Vec T, ti, lt, lp;                                     // T, 1/T, ln T, ln(Pstd/(R T))
  LANES {
    T[l] = vmax(y[n][l], 200.0);
    ti[l] = 1.0 / T[l];
    lt[l] = vlog(T[l]);
    lp[l] = lpr - lt[l];
  }
  for (int i = 0; i < n; ++i) {
    const Janaf& a = th[i];
    Vec &e = w.s[i], &h = w.h[i], &cp = w.cp[i], &dcp = w.dcp[i];
    double u[7], v[7];                                   // unconditional copies: conditional loads would stop vectorisation
    for (int q = 0; q < 7; ++q) { u[q] = a.hi[q]; v[q] = a.lo[q]; }
    const double tc = a.t_common;
    LANES {
      const bool up = T[l] >= tc;
      const double a0 = up ? u[0] : v[0], a1 = up ? u[1] : v[1], a2 = up ? u[2] : v[2], a3 = up ? u[3] : v[3], a4 = up ? u[4] : v[4],
                   a5 = up ? u[5] : v[5], a6 = up ? u[6] : v[6], t = T[l];
      cp[l] = a0 + t * (a1 + t * (a2 + t * (a3 + t * a4)));
      dcp[l] = a1 + t * (2 * a2 + t * (3 * a3 + t * 4 * a4));
      h[l] = a0 + t * (a1 / 2 + t * (a2 / 3 + t * (a3 / 4 + t * a4 / 5))) + a5 * ti[l];
      const double s = a0 * lt[l] + t * (a1 + t * (a2 / 2 + t * (a3 / 3 + t * a4 / 4))) + a6;
      e[l] = lp[l] - h[l] + s;                            // ln of Pstd/(R T) exp(-g/RT)
    }
  }
  double* ws = w.s[0].v;
#pragma omp simd
  for (int q = 0; q < n * W; ++q) ws[q] = vexp(ws[q]);
  for (int i = 0; i < n; ++i) LANES w.si[i][l] = 1.0 / w.s[i][l];
  Vec total;
  LANES total[l] = 0.0;
  for (int i = 0; i < n; ++i) LANES { w.n[i][l] = vmax(y[i][l], 0.0); total[l] += w.n[i][l]; }
  Vec rho;                                               // 1 at fixed density, where y holds c = rho n already
  LANES rho[l] = 1.0;
  if (p > 0) LANES { rho[l] = p * ti[l] / (kR * total[l]); total[l] *= rho[l]; }
  for (int i = 0; i < n; ++i) LANES w.c[i][l] = rho[l] * w.n[i][l];
  Mat ti32;
  if (jac) {
    LANES ti32[l] = static_cast<Real>(ti[l]);
    for (int i = 0; i < n; ++i) LANES { w.c32[i][l] = real(w.c[i][l], kLeastC); w.h32[i][l] = static_cast<Real>(w.h[i][l]); }
  }
  for (size_t b = 0; b < body.size(); ++b) {
    Vec M = total;
    for (int e = body[b].begin; e < body[b].end; ++e) LANES M[l] += exc[e].nu * w.c[exc[e].to][l];
    w.m[b] = M;
  }
  const int na = static_cast<int>(arr.size()), nr = static_cast<int>(rx.size());
  for (int r = 0; r < na; ++r) LANES w.k[r][l] = arr[r].ln_a + arr[r].beta * lt[l] - arr[r].ta * ti[l];
  double* k = w.k[0].v;                                   // every exponential in one contiguous loop
#pragma omp simd
  for (int q = 0; q < na * W; ++q) k[q] = vexp(k[q]);
  w.clock.lap(w.constants);

  for (int i = 0; i < neq; ++i) LANES f[i][l] = 0.0;
  if (jac) for (int q = 0; q < nnz; ++q) LANES w.j[q][l] = 0.0;
  for (int q = 0; q < nr; ++q) {
    const Rxn& r = rx[q];
    Vec kf = w.k[q], kr;
    Mat dk;                                               // d(ln kf)/dT
    if (jac) { const Real b = static_cast<Real>(arr[q].beta), e = static_cast<Real>(arr[q].ta); LANES dk[l] = (b + e * ti32[l]) * ti32[l]; }
    if (r.m >= 0 && r.k0 < 0) LANES kf[l] *= w.m[r.m][l];
    if (r.k0 >= 0) {
      const Arrhenius& a0 = arr[r.k0];
      Vec pr;
      LANES { pr[l] = w.k[r.k0][l] * w.m[r.m][l] / kf[l]; kf[l] *= pr[l] / (1.0 + pr[l]); }
      if (jac) LANES dk[l] += static_cast<Real>(((a0.beta + a0.ta * ti[l]) * ti[l] - dk[l]) / (1.0 + pr[l]));  // broadening's derivative left out (W-method)
      if (r.troe[1] != 0) {
        constexpr double kLog10 = 0.43429448190325182765, kLn10 = 2.30258509299404568402;
        LANES {
          const double fc = (1 - r.troe[0]) * vexp(-T[l] / r.troe[1]) + r.troe[0] * vexp(-T[l] / r.troe[2]) + vexp(-r.troe[3] * ti[l]);
          const double lf = kLog10 * vlog(vmax(fc, 1e-15)), c = kLog10 * vlog(vmax(pr[l], 1e-15)) - 0.4 - 0.67 * lf;
          const double x = c / (0.75 - 1.27 * lf - 0.14 * c);
          kf[l] *= vexp(kLn10 * lf / (1.0 + x * x));
        }
      }
    }
    if (r.reversible) {                                   // 1/Kc = product of s over the reactants / over the products; in turns, so that nothing overflows
      const Vec *a = &w.s[r.in[0]], *b = &w.s[r.in[1]], *c = &w.s[r.in[2]], *d = &w.si[r.in[3]], *e = &w.si[r.in[4]], *g = &w.si[r.in[5]];
      LANES kr[l] = kf[l] * ((*a)[l] * (*d)[l]) * ((*b)[l] * (*e)[l]) * ((*c)[l] * (*g)[l]);
    }
    else LANES kr[l] = 0.0;
    const Vec *a = &w.c[r.in[0]], *b = &w.c[r.in[1]], *c = &w.c[r.in[2]], *d = &w.c[r.in[3]], *e = &w.c[r.in[4]], *g = &w.c[r.in[5]];
    Vec qf, qr, qn;
    LANES {
      qf[l] = kf[l] * (*a)[l] * (*b)[l] * (*c)[l];
      qr[l] = kr[l] * (*d)[l] * (*e)[l] * (*g)[l];
      qn[l] = qf[l] - qr[l];
    }
    for (int t = r.net; t < r.net_end; ++t) LANES f[net[t].to][l] += net[t].nu * qn[l];
    if (!jac) continue;
    Mat dq[7], k1, k2, q1, q2, dh;
    LANES { k1[l] = real(kf[l], kLeastK); q1[l] = real(qf[l], kLeastRate); }
    LANES { k2[l] = real(kr[l], kLeastK); q2[l] = real(qr[l], kLeastRate); }
    { const Real dn = static_cast<Real>(-r.dn); LANES dh[l] = dn; }
    if (r.reversible) for (int t = r.net; t < r.net_end; ++t) { const Real nu = static_cast<Real>(net[t].nu); const Mat& h = w.h32[net[t].to]; LANES dh[l] += nu * h[l]; }
    LANES dq[0][l] = q1[l] * dk[l] - q2[l] * (dk[l] - dh[l] * ti32[l]);
    const Mat *a32 = &w.c32[r.in[0]], *b32 = &w.c32[r.in[1]], *c3 = &w.c32[r.in[2]], *d32 = &w.c32[r.in[3]], *e32 = &w.c32[r.in[4]], *g32 = &w.c32[r.in[5]];
    LANES {
      dq[1][l] = k1[l] * (*b32)[l] * (*c3)[l]; dq[2][l] = k1[l] * (*a32)[l] * (*c3)[l]; dq[3][l] = k1[l] * (*a32)[l] * (*b32)[l];
      dq[4][l] = k2[l] * (*e32)[l] * (*g32)[l]; dq[5][l] = k2[l] * (*d32)[l] * (*g32)[l]; dq[6][l] = k2[l] * (*d32)[l] * (*e32)[l];
    }
    const int end = q + 1 < nr ? rx[q + 1].jac[0] : static_cast<int>(jac_t.size()) - 1;
    for (int v = 0; v < 7; ++v)
      for (int t = r.jac[v]; t < (v < 6 ? r.jac[v + 1] : end); ++t) { const Real nu = static_cast<Real>(jac_t[t].nu); Mat& to = w.j[jac_t[t].to]; LANES to[l] += nu * dq[v][l]; }
  }

  if (p > 0) {                                           // from omega(c, T) to omega(rho n, T)/rho; rho's dependence on n is left out (W-method)
    Vec ir;
    LANES ir[l] = 1.0 / rho[l];
    if (jac) {
      for (int i = 0; i < n; ++i) LANES w.ct[i][l] = real(f[i][l], kLeastRate);
      for (int k = 0; k < nnz; ++k) {
        const int i = row_of[k], j = col_of[k];
        if (i < n && j < n) LANES w.ct[i][l] -= w.j[k][l] * w.c32[j][l];
      }
      for (int i = 0; i < n; ++i) { const int k = t_col_slot[i]; LANES w.j[k][l] = static_cast<Real>((w.j[k][l] + w.ct[i][l] * ti[l]) * ir[l]); }
    }
    for (int i = 0; i < n; ++i) LANES f[i][l] *= ir[l];
    if (src) for (int i = 0; i < n; ++i) LANES f[i][l] += src[i][l];
  }

  // Energy: dT/dt = (source/R - T sum(h/RT dn/dt)) / sum(n cp/R)
  Vec hw, cc, ic;
  LANES { hw[l] = 0.0; cc[l] = 0.0; }
  for (int i = 0; i < n; ++i) LANES { hw[l] += w.h[i][l] * f[i][l]; cc[l] += w.n[i][l] * w.cp[i][l]; }
  Vec sh;
  LANES sh[l] = 0.0;
  if (src) LANES sh[l] = src[n][l] / kR;
  LANES { ic[l] = 1.0 / cc[l]; f[n][l] = (sh[l] - T[l] * hw[l]) * ic[l]; }
  if (!jac) return;
  for (int i = 0; i < n; ++i) LANES w.ct[i][l] = static_cast<Real>(T[l] * ic[l] * w.h[i][l]);
  for (int k = 0; k < nnz; ++k) {
    const int i = row_of[k];
    if (i < n) { Mat& to = w.j[t_row_slot[col_of[k]]]; LANES to[l] -= w.ct[i][l] * w.j[k][l]; }
  }
  Vec cpw, cdc;
  LANES { cpw[l] = 0.0; cdc[l] = 0.0; }
  for (int i = 0; i < n; ++i) {
    LANES w.j[t_row_slot[i]][l] -= static_cast<Real>(f[n][l] * ic[l] * w.cp[i][l]);
    LANES { cpw[l] += w.cp[i][l] * f[i][l]; cdc[l] += w.n[i][l] * w.dcp[i][l]; }
  }
  LANES w.j[diag[n]][l] -= static_cast<Real>(ic[l] * (cpw[l] + f[n][l] * cdc[l]));
}

// Row-by-row LU without pivoting; the diagonal is stored inverted. Each row is unpacked into a dense work row (it stays in L1),
// so one column index per stored entry is enough and the rows of U are read contiguously.
void Integrator::Tables::factor(Mat* a) const {
  Mat w[kMaxEq];
  for (int k = 0; k < neq; ++k) {
    for (int s1 = row[k]; s1 < row[k + 1]; ++s1) w[col[s1]] = a[s1];
    for (int s1 = row[k]; s1 < piv[k]; ++s1) {
      const int q = col[s1];
      const Mat& d = a[piv[q]];
      Mat m = w[q];
      LANES m[l] = keep(m[l] * d[l]);
      w[q] = m;
      for (int u = piv[q] + 1; u < row[q + 1]; ++u) {
        Mat& t = w[col[u]];
        const Mat& au = a[u];
        LANES t[l] -= m[l] * au[l];
      }
    }
    for (int s1 = row[k]; s1 < row[k + 1]; ++s1) { const Mat& t = w[col[s1]]; Mat& to = a[s1]; LANES to[l] = keep(t[l]); }
    LANES a[piv[k]][l] = 1 / w[k][l];
  }
}

void Integrator::Tables::solve(const Mat* a, Vec* b) const {
  Mat z[kMaxEq];
  for (int k = 0; k < neq; ++k) {
    Mat x;
    const Vec& r = b[order[k]];
    LANES x[l] = real(r[l], kLeastRate);
    for (int s1 = row[k]; s1 < piv[k]; ++s1) { const Mat& c = z[col[s1]]; LANES x[l] -= a[s1][l] * c[l]; }
    z[k] = x;
  }
  for (int k = neq - 1; k >= 0; --k) {
    Mat x = z[k];
    for (int s1 = piv[k] + 1; s1 < row[k + 1]; ++s1) { const Mat& c = z[col[s1]]; LANES x[l] -= a[s1][l] * c[l]; }
    const Mat& d = a[piv[k]];
    LANES x[l] *= d[l];
    z[k] = x;
  }
  for (int k = 0; k < neq; ++k) LANES b[order[k]][l] = z[k][l];
}

Integrator::Integrator(const Mechanism& m) : t_(std::make_unique<Tables>(m)) {}
Integrator::~Integrator() = default;

void Integrator::rhs(const double* y, double* dydt) const {
  const Tables& t = *t_;
  Tables::Work w = t.work();
  std::vector<Vec> x(t.neq), f(t.neq);
  for (int i = 0; i < t.neq; ++i) LANES x[i][l] = y[i];
  t.rates(x.data(), f.data(), w, false);
  for (int i = 0; i < t.neq; ++i) dydt[i] = f[i][0];
}

void Integrator::advance(int cells, double dt, double* y, double* h, const Tolerance& tol, Stats& stats, int* steps) const {
  run(cells, dt, 0.0, y, nullptr, h, tol, stats, steps);
}

void Integrator::advance_constant_pressure(int cells, double dt, double p, double* y, const double* source, double* h, const Tolerance& tol, Stats& stats,
                                           int* steps) const {
  run(cells, dt, p, y, source, h, tol, stats, steps);
}

// p = 0: fixed density, y holds c, clipped at zero on exit. p > 0: constant pressure, y holds n, never clipped.
void Integrator::run(int cells, double dt, double p, double* y, const double* source, double* h, const Tolerance& tol, Stats& stats, int* steps) const {
  const Tables& t = *t_;
  const int neq = t.neq, n = t.n;
  const Scheme& sch = tol.stages == 2 ? t.two : t.four;
  Tables::Work w = t.work();
  std::vector<Vec> x(neq), f(neq), yt(neq), yn(neq), u(4 * neq), sv(source ? neq : 0);
  std::vector<Mat> a(t.nnz);
  const Vec* src = source ? sv.data() : nullptr;
  int cell[W], next = 0, active = 0;
  double left[W], hl[W], keep[W], first[W];
  bool grew[W];
  int count[W];
  auto load = [&](int l) {                                // give lane l the next cell; an idle lane keeps its last state
    cell[l] = next < cells ? next++ : -1;
    if (cell[l] < 0) return;
    ++active;
    for (int i = 0; i < neq; ++i) x[i][l] = y[cell[l] * neq + i];
    if (source) for (int i = 0; i < neq; ++i) sv[i][l] = source[cell[l] * neq + i];
    left[l] = dt; count[l] = 0; grew[l] = true; first[l] = 0;
    keep[l] = h[cell[l]] > 0 ? h[cell[l]] : 1e-7;
    hl[l] = std::min(keep[l], dt);
  };
  for (int l = 0; l < W; ++l) load(l);
  for (int l = 0; l < W; ++l)
    if (cell[l] < 0) { for (int i = 0; i < neq; ++i) { x[i][l] = x[i][0]; if (source) sv[i][l] = sv[i][0]; } hl[l] = hl[0]; }
  stats.lu_nonzeros = t.nnz;

  double* sec = stats.seconds;
  while (active > 0) {
    w.clock.lap(sec[Stats::rest]);
    t.rates(x.data(), f.data(), w, true, p, src);
    w.clock.lap(sec[Stats::rates_jacobian]);
    Vec ih, ihg;
    LANES { ih[l] = 1.0 / hl[l]; ihg[l] = ih[l] / sch.gamma; }
    for (int k = 0; k < t.nnz; ++k) LANES a[k][l] = -w.j[k][l];
    for (int i = 0; i < neq; ++i) LANES a[t.diag[i]][l] += static_cast<Real>(ihg[l]);
    w.clock.lap(sec[Stats::rest]);
    t.factor(a.data());
    w.clock.lap(sec[Stats::lu]);
    for (int s = 0; s < sch.stages; ++s) {
      Vec* us = &u[s * neq];
      if (s > 0) {
        for (int i = 0; i < neq; ++i) {
          Vec z = x[i];
          for (int q = 0; q < s; ++q) { const double c = sch.a[s][q]; LANES z[l] += c * u[q * neq + i][l]; }
          yt[i] = z;
        }
        w.clock.lap(sec[Stats::rest]);
        t.rates(yt.data(), f.data(), w, false, p, src);
        w.clock.lap(sec[Stats::rates]);
      }
      for (int i = 0; i < neq; ++i) {
        Vec z = f[i];
        for (int q = 0; q < s; ++q) { const double c = sch.c[s][q]; LANES z[l] += c * ih[l] * u[q * neq + i][l]; }
        us[i] = z;
      }
      w.clock.lap(sec[Stats::rest]);
      t.solve(a.data(), us);
      w.clock.lap(sec[Stats::solves]);
    }
    Vec err;
    LANES err[l] = 0.0;
    for (int i = 0; i < neq; ++i) {
      const double at = i < n ? tol.abs_c : tol.abs_t;
      Vec z = x[i], dz;
      LANES dz[l] = 0.0;
      for (int s = 0; s < sch.stages; ++s) LANES { z[l] += sch.m[s] * u[s * neq + i][l]; dz[l] += sch.e[s] * u[s * neq + i][l]; }
      yn[i] = z;
      LANES {
        const double d = dz[l];
        const double sc = at + tol.rel * vmax(std::fabs(x[i][l]), std::fabs(yn[i][l]));
        err[l] += (d / sc) * (d / sc);
      }
    }
    stats.lane_steps += W;
    for (int l = 0; l < W; ++l) {
      if (cell[l] < 0) continue;
      const double e = std::sqrt(err[l] / neq);
      const bool ok = e <= 1.0;                           // false for NaN
      double fac = std::isfinite(e) ? 0.9 * (sch.order == 2 ? std::cbrt(1.0 / std::max(e, 1e-6)) : std::sqrt(1.0 / std::max(e, 1e-6))) : 0.1;
      fac = std::clamp(fac, 0.1, 6.0);
      if (!ok) {
        ++stats.rejected;
        hl[l] *= std::min(fac, 0.9);
        keep[l] = hl[l];
        grew[l] = false;
        if (hl[l] < 1e-18) { std::fprintf(stderr, "chemistry: step size underflow, T = %g\n", x[n][l]); std::exit(1); }
        continue;
      }
      ++stats.steps; ++count[l];
      for (int i = 0; i < neq; ++i) x[i][l] = yn[i][l];
      if (first[l] == 0) first[l] = hl[l] >= keep[l] * (1 - 1e-12) ? hl[l] * std::min(fac, 2.0) : keep[l];
      const bool full = hl[l] >= keep[l] * (1 - 1e-12);   // this step was not shortened to end at dt
      left[l] -= hl[l];
      const double want = hl[l] * (grew[l] ? fac : std::min(fac, 1.0));
      if (full || want < keep[l]) keep[l] = want;
      grew[l] = true;
      if (left[l] <= 1e-12 * dt) {
        double* out = y + cell[l] * neq;
        for (int i = 0; i < n; ++i) out[i] = p > 0 ? x[i][l] : std::max(x[i][l], 0.0);
        out[n] = x[n][l];
        h[cell[l]] = first[l];                            // the next flow step perturbs the cell in the same way
        if (steps) steps[cell[l]] = count[l];
        --active;
        load(l);
      } else {
        hl[l] = std::min(keep[l], left[l]);
      }
    }
  }
  w.clock.lap(sec[Stats::rest]);
  sec[Stats::constants] += w.constants;
}

}  // namespace cf2d::chemistry
