#include "chemistry/integrator.hpp"

#include <algorithm>
#include <cmath>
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

constexpr int W = CF2D_LANES;
struct alignas(8 * W) Vec {
  double v[W];
  double& operator[](int l) { return v[l]; }
  double operator[](int l) const { return v[l]; }
};

// ROS34PW2 (Rang & Angermann, BIT 45, 2005): order 3 for any matrix in place of the Jacobian, stiffly accurate, embedded order 2.
constexpr double kGamma = 4.3586652150845900e-01;
constexpr double kAlpha[4][4] = {{0, 0, 0, 0},
                                 {8.7173304301691801e-01, 0, 0, 0},
                                 {8.4457060015369423e-01, -1.1299064236484185e-01, 0, 0},
                                 {0, 0, 1, 0}};
constexpr double kGam[4][4] = {{kGamma, 0, 0, 0},
                               {-8.7173304301691801e-01, kGamma, 0, 0},
                               {-9.0338057013044082e-01, 5.4180672388095326e-02, kGamma, 0},
                               {2.4212380706095346e-01, -1.2232505839045147e+00, 5.4526025533510214e-01, kGamma}};
constexpr double kB[4] = {2.4212380706095346e-01, -1.2232505839045147e+00, 1.5452602553351020e+00, kGamma};
constexpr double kBhat[4] = {3.7810903145819369e-01, -9.6042292212423178e-02, 0.5, 2.1793326075422950e-01};

// The usual change of variables u = Gamma k, which removes the matrix-vector products: a = alpha Gamma^-1, c = I/gamma - Gamma^-1.
struct Scheme {
  double a[4][4] = {}, c[4][4] = {}, m[4] = {}, e[4] = {};
  Scheme() {
    double inv[4][4] = {};
    for (int j = 0; j < 4; ++j)
      for (int i = j; i < 4; ++i) {
        double s = i == j ? 1.0 : 0.0;
        for (int k = j; k < i; ++k) s -= kGam[i][k] * inv[k][j];
        inv[i][j] = s / kGamma;
      }
    for (int i = 0; i < 4; ++i)
      for (int j = 0; j < 4; ++j) {
        for (int k = 0; k < 4; ++k) a[i][j] += kAlpha[i][k] * inv[k][j];
        c[i][j] = (i == j ? 1.0 / kGamma : 0.0) - inv[i][j];
        m[j] += kB[i] * inv[i][j];
        e[j] += (kB[i] - kBhat[i]) * inv[i][j];
      }
  }
};

}  // namespace

struct Integrator::Tables {
  struct Term { int species; double nu; };
  struct Deriv { int slot; double nu; };                 // d(rate)/d(c_j) goes to slot (i, j) with weight nu_i
  struct Rxn {
    RateKind kind;
    bool reversible;
    int nl, nr, lhs[4], rhs[4];
    Arrhenius k, k0;
    double troe[4], dn;                                  // dn: net change of moles
    std::vector<Term> net;
    std::vector<Deriv> d_lhs[4], d_rhs[4], d_t;
    std::vector<double> eff;
  };
  struct Elim { int l, pivot, begin, end; };             // row_i -= L_ik * row_k over the pairs [begin, end)
  struct Pair { int target, u; };

  int n = 0, neq = 0, nnz = 0;
  std::vector<Janaf> th;
  std::vector<Rxn> rx;
  std::vector<int> diag, row_of, col_of;                 // per slot, in the original numbering
  std::vector<int> t_row_slot;                           // slot (T, j)
  std::vector<int> t_col_slot;                           // slot (i, T)
  std::vector<Elim> elim;
  std::vector<Pair> pairs;
  std::vector<int> order;
  struct Entry { int slot, col; };
  std::vector<std::vector<Entry>> lower, upper;          // by elimination position; col in the original numbering
  Scheme s;

  explicit Tables(const Mechanism& m);

  struct Work {
    std::vector<Vec> g, h, cp, dcp, j;                   // per species: g/RT, h/RT, cp/R, d(cp/R)/dT; j: Jacobian slots
  };
  void rates(const Vec* y, Vec* f, Work& w, bool jac) const;
  void factor(Vec* a) const;
  void solve(const Vec* a, Vec* b) const;
};

Integrator::Tables::Tables(const Mechanism& m) : n(static_cast<int>(m.species.size())), neq(n + 1), th(m.thermo) {
  std::vector<std::set<int>> p(neq);
  for (int i = 0; i < neq; ++i) { p[i].insert(i); p[i].insert(n); p[n].insert(i); }
  for (const Reaction& r : m.reactions) {
    Rxn q{};
    q.kind = r.kind; q.reversible = r.reversible; q.k = r.k; q.k0 = r.k0; q.eff = r.efficiency;
    q.nl = static_cast<int>(r.lhs.size()); q.nr = static_cast<int>(r.rhs.size());
    if (q.nl > 4 || q.nr > 4) { std::fprintf(stderr, "chemistry: more than 4 molecules on one side\n"); std::exit(1); }
    std::copy(r.lhs.begin(), r.lhs.end(), q.lhs);
    std::copy(r.rhs.begin(), r.rhs.end(), q.rhs);
    std::copy(r.troe, r.troe + 4, q.troe);
    q.dn = q.nr - q.nl;
    std::vector<double> nu(n, 0.0);
    for (int i : r.lhs) nu[i] -= 1;
    for (int i : r.rhs) nu[i] += 1;
    for (int i = 0; i < n; ++i)
      if (nu[i] != 0) q.net.push_back({i, nu[i]});
    for (const Term& t : q.net) {
      for (int j : r.lhs) p[t.species].insert(j);
      if (r.reversible) for (int j : r.rhs) p[t.species].insert(j);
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
  std::vector<int> pos(neq);
  for (int k = 0; k < neq; ++k) pos[order[k]] = k;
  std::vector<int> slot(neq * neq, -1);
  for (int i = 0; i < neq; ++i)
    for (int j : p[i]) { slot[i * neq + j] = nnz++; row_of.push_back(i); col_of.push_back(j); }
  for (int i = 0; i < neq; ++i) { diag.push_back(slot[i * neq + i]); t_row_slot.push_back(slot[n * neq + i]); t_col_slot.push_back(slot[i * neq + n]); }
  lower.resize(neq); upper.resize(neq);
  for (int k = 0; k < neq; ++k) {
    const int r = order[k];
    for (int j : p[r]) {
      if (pos[j] < k) lower[k].push_back({slot[r * neq + j], j});
      if (pos[j] > k) upper[k].push_back({slot[r * neq + j], j});
    }
    for (int i = k + 1; i < neq; ++i) {
      const int ri = order[i], l = slot[ri * neq + r];
      if (l < 0) continue;
      const int b = static_cast<int>(pairs.size());
      for (int j : p[r]) if (pos[j] > k) pairs.push_back({slot[ri * neq + j], slot[r * neq + j]});
      elim.push_back({l, diag[r], b, static_cast<int>(pairs.size())});
    }
  }
  for (Rxn& q : rx) {
    for (const Term& t : q.net) {
      for (int a = 0; a < q.nl; ++a) q.d_lhs[a].push_back({slot[t.species * neq + q.lhs[a]], t.nu});
      if (q.reversible) for (int a = 0; a < q.nr; ++a) q.d_rhs[a].push_back({slot[t.species * neq + q.rhs[a]], t.nu});
      q.d_t.push_back({slot[t.species * neq + n], t.nu});
    }
  }
}

void Integrator::Tables::rates(const Vec* y, Vec* f, Work& w, bool jac) const {
  const double lpr = std::log(kPstd / kR);
  Vec T, ti, lt, lp;                                     // T, 1/T, ln T, ln(Pstd/(R T))
  LANES {
    T[l] = std::max(y[n][l], 200.0);
    ti[l] = 1.0 / T[l];
    lt[l] = vlog(T[l]);
    lp[l] = lpr - lt[l];
  }
  for (int i = 0; i < n; ++i) {
    const Janaf& a = th[i];
    Vec &g = w.g[i], &h = w.h[i], &cp = w.cp[i], &dcp = w.dcp[i];
    LANES {
      const bool up = T[l] >= a.t_common;
      const double a0 = up ? a.hi[0] : a.lo[0], a1 = up ? a.hi[1] : a.lo[1], a2 = up ? a.hi[2] : a.lo[2], a3 = up ? a.hi[3] : a.lo[3],
                   a4 = up ? a.hi[4] : a.lo[4], a5 = up ? a.hi[5] : a.lo[5], a6 = up ? a.hi[6] : a.lo[6], t = T[l];
      cp[l] = a0 + t * (a1 + t * (a2 + t * (a3 + t * a4)));
      dcp[l] = a1 + t * (2 * a2 + t * (3 * a3 + t * 4 * a4));
      h[l] = a0 + t * (a1 / 2 + t * (a2 / 3 + t * (a3 / 4 + t * a4 / 5))) + a5 * ti[l];
      const double s = a0 * lt[l] + t * (a1 + t * (a2 / 2 + t * (a3 / 3 + t * a4 / 4))) + a6;
      g[l] = h[l] - s;
    }
  }
  for (int i = 0; i < neq; ++i) LANES f[i][l] = 0.0;
  if (jac) for (int k = 0; k < nnz; ++k) LANES w.j[k][l] = 0.0;

  for (const Rxn& r : rx) {
    Vec kf, kr, dkf, dkr;                                // rate constants and their d(ln k)/dT
    LANES {
      kf[l] = vexp(r.k.ln_a + r.k.beta * lt[l] - r.k.ta * ti[l]);
      dkf[l] = (r.k.beta + r.k.ta * ti[l]) * ti[l];
    }
    if (r.kind != RateKind::arrhenius) {
      Vec M;
      LANES M[l] = 0.0;
      for (int i = 0; i < n; ++i) { const double e = r.eff[i]; LANES M[l] += e * std::max(y[i][l], 0.0); }
      if (r.kind == RateKind::third_body) {
        LANES kf[l] *= M[l];
      } else {
        LANES {
          const double k0 = vexp(r.k0.ln_a + r.k0.beta * lt[l] - r.k0.ta * ti[l]);
          const double pr = k0 * M[l] / kf[l], dk0 = (r.k0.beta + r.k0.ta * ti[l]) * ti[l];
          kf[l] *= pr / (1.0 + pr);
          dkf[l] += (dk0 - dkf[l]) / (1.0 + pr);         // the broadening factor's own derivative is left out (W-method)
          M[l] = pr;
        }
        if (r.kind == RateKind::troe) {
          constexpr double kLog10 = 0.43429448190325182765, kLn10 = 2.30258509299404568402;
          LANES {
            const double fc = (1 - r.troe[0]) * vexp(-T[l] / r.troe[1]) + r.troe[0] * vexp(-T[l] / r.troe[2]) + vexp(-r.troe[3] * ti[l]);
            const double lf = kLog10 * vlog(std::max(fc, 1e-15)), lpr10 = kLog10 * vlog(std::max(M[l], 1e-15));
            const double c = -0.4 - 0.67 * lf, nn = 0.75 - 1.27 * lf, x = (lpr10 + c) / (nn - 0.14 * (lpr10 + c));
            kf[l] *= vexp(kLn10 * lf / (1.0 + x * x));
          }
        }
      }
    }
    if (r.reversible) {
      Vec dg, dh;
      LANES { dg[l] = -r.dn * lp[l]; dh[l] = 0.0; }
      for (const Term& t : r.net) LANES { dg[l] += t.nu * w.g[t.species][l]; dh[l] += t.nu * w.h[t.species][l]; }
      LANES {
        kr[l] = kf[l] * vexp(dg[l]);
        dkr[l] = dkf[l] - (dh[l] - r.dn) * ti[l];
      }
    } else {
      LANES { kr[l] = 0.0; dkr[l] = 0.0; }
    }
    Vec cl[4], cr[4], qf, qr;
    for (int a = 0; a < r.nl; ++a) LANES cl[a][l] = std::max(y[r.lhs[a]][l], 0.0);
    for (int a = 0; a < r.nr; ++a) LANES cr[a][l] = std::max(y[r.rhs[a]][l], 0.0);
    LANES { qf[l] = kf[l]; qr[l] = kr[l]; }
    for (int a = 0; a < r.nl; ++a) LANES qf[l] *= cl[a][l];
    for (int a = 0; a < r.nr; ++a) LANES qr[l] *= cr[a][l];
    for (const Term& t : r.net) LANES f[t.species][l] += t.nu * (qf[l] - qr[l]);
    if (!jac) continue;
    for (int a = 0; a < r.nl; ++a) {
      Vec d = kf;
      for (int b = 0; b < r.nl; ++b) if (b != a) LANES d[l] *= cl[b][l];
      for (const Deriv& e : r.d_lhs[a]) LANES w.j[e.slot][l] += e.nu * d[l];
    }
    if (r.reversible)
      for (int a = 0; a < r.nr; ++a) {
        Vec d = kr;
        for (int b = 0; b < r.nr; ++b) if (b != a) LANES d[l] *= cr[b][l];
        for (const Deriv& e : r.d_rhs[a]) LANES w.j[e.slot][l] -= e.nu * d[l];
      }
    Vec dt;
    LANES dt[l] = qf[l] * dkf[l] - qr[l] * dkr[l];
    for (const Deriv& e : r.d_t) LANES w.j[e.slot][l] += e.nu * dt[l];
  }

  // Energy: dT/dt = -T sum(h/RT omega) / sum(c cp/R)
  Vec hw, cc, ic;
  LANES { hw[l] = 0.0; cc[l] = 0.0; }
  for (int i = 0; i < n; ++i) LANES { hw[l] += w.h[i][l] * f[i][l]; cc[l] += std::max(y[i][l], 0.0) * w.cp[i][l]; }
  LANES { ic[l] = 1.0 / cc[l]; f[n][l] = -T[l] * hw[l] * ic[l]; }
  if (!jac) return;
  for (int k = 0; k < nnz; ++k) {
    const int i = row_of[k], tgt = t_row_slot[col_of[k]];
    if (i < n) LANES w.j[tgt][l] -= T[l] * ic[l] * w.h[i][l] * w.j[k][l];
  }
  Vec cpw, cdc;
  LANES { cpw[l] = 0.0; cdc[l] = 0.0; }
  for (int i = 0; i < n; ++i) {
    LANES w.j[t_row_slot[i]][l] -= f[n][l] * ic[l] * w.cp[i][l];
    LANES { cpw[l] += w.cp[i][l] * f[i][l]; cdc[l] += std::max(y[i][l], 0.0) * w.dcp[i][l]; }
  }
  LANES w.j[diag[n]][l] -= ic[l] * (cpw[l] + f[n][l] * cdc[l]);
}

void Integrator::Tables::factor(Vec* a) const {           // no pivoting; pivots are stored inverted
  size_t e = 0;
  for (int k = 0; k < neq; ++k) {
    Vec& d = a[diag[order[k]]];
    LANES d[l] = 1.0 / d[l];
    for (; e < elim.size() && elim[e].pivot == diag[order[k]]; ++e) {
      const Elim& x = elim[e];
      Vec m = a[x.l];
      LANES m[l] *= d[l];
      a[x.l] = m;
      for (int q = x.begin; q < x.end; ++q) {
        Vec& t = a[pairs[q].target];
        const Vec& u = a[pairs[q].u];
        LANES t[l] -= m[l] * u[l];
      }
    }
  }
}

void Integrator::Tables::solve(const Vec* a, Vec* b) const {
  for (int k = 0; k < neq; ++k) {
    Vec x = b[order[k]];
    for (const Entry& e : lower[k]) LANES x[l] -= a[e.slot][l] * b[e.col][l];
    b[order[k]] = x;
  }
  for (int k = neq - 1; k >= 0; --k) {
    Vec x = b[order[k]];
    for (const Entry& e : upper[k]) LANES x[l] -= a[e.slot][l] * b[e.col][l];
    const Vec& d = a[diag[order[k]]];
    LANES x[l] *= d[l];
    b[order[k]] = x;
  }
}

Integrator::Integrator(const Mechanism& m) : t_(std::make_unique<Tables>(m)) {}
Integrator::~Integrator() = default;

void Integrator::rhs(const double* y, double* dydt) const {
  const Tables& t = *t_;
  Tables::Work w;
  w.g.resize(t.n); w.h.resize(t.n); w.cp.resize(t.n); w.dcp.resize(t.n);
  std::vector<Vec> x(t.neq), f(t.neq);
  for (int i = 0; i < t.neq; ++i) LANES x[i][l] = y[i];
  t.rates(x.data(), f.data(), w, false);
  for (int i = 0; i < t.neq; ++i) dydt[i] = f[i][0];
}

void Integrator::advance(int cells, double dt, double* y, double* h, const Tolerance& tol, Stats& stats, int* steps) const {
  const Tables& t = *t_;
  const int neq = t.neq, n = t.n;
  Tables::Work w;
  w.g.resize(n); w.h.resize(n); w.cp.resize(n); w.dcp.resize(n); w.j.resize(t.nnz);
  std::vector<Vec> x(neq), f(neq), yt(neq), yn(neq), u(4 * neq), a(t.nnz);
  int cell[W], next = 0, active = 0;
  double left[W], hl[W], keep[W];
  bool grew[W];
  int count[W];
  auto load = [&](int l) {                                // give lane l the next cell; an idle lane keeps its last state
    cell[l] = next < cells ? next++ : -1;
    if (cell[l] < 0) return;
    ++active;
    for (int i = 0; i < neq; ++i) x[i][l] = y[cell[l] * neq + i];
    left[l] = dt; count[l] = 0; grew[l] = true;
    keep[l] = h[cell[l]] > 0 ? h[cell[l]] : 1e-7;
    hl[l] = std::min(keep[l], dt);
  };
  for (int l = 0; l < W; ++l) load(l);
  for (int l = 0; l < W; ++l)
    if (cell[l] < 0) { for (int i = 0; i < neq; ++i) x[i][l] = x[i][0]; hl[l] = hl[0]; }
  stats.lu_nonzeros = t.nnz;

  while (active > 0) {
    t.rates(x.data(), f.data(), w, true);
    Vec ih, ihg;
    LANES { ih[l] = 1.0 / hl[l]; ihg[l] = ih[l] / kGamma; }
    for (int k = 0; k < t.nnz; ++k) LANES a[k][l] = -w.j[k][l];
    for (int i = 0; i < neq; ++i) LANES a[t.diag[i]][l] += ihg[l];
    t.factor(a.data());
    for (int s = 0; s < 4; ++s) {
      Vec* us = &u[s * neq];
      if (s > 0) {
        for (int i = 0; i < neq; ++i) {
          Vec z = x[i];
          for (int q = 0; q < s; ++q) { const double c = t.s.a[s][q]; LANES z[l] += c * u[q * neq + i][l]; }
          yt[i] = z;
        }
        t.rates(yt.data(), f.data(), w, false);
      }
      for (int i = 0; i < neq; ++i) {
        Vec z = f[i];
        for (int q = 0; q < s; ++q) { const double c = t.s.c[s][q]; LANES z[l] += c * ih[l] * u[q * neq + i][l]; }
        us[i] = z;
      }
      t.solve(a.data(), us);
    }
    Vec err;
    LANES err[l] = 0.0;
    for (int i = 0; i < neq; ++i) {
      const double at = i < n ? tol.abs_c : tol.abs_t;
      LANES {
        const double u0 = u[i][l], u1 = u[neq + i][l], u2 = u[2 * neq + i][l], u3 = u[3 * neq + i][l];
        yn[i][l] = x[i][l] + t.s.m[0] * u0 + t.s.m[1] * u1 + t.s.m[2] * u2 + t.s.m[3] * u3;
        const double d = t.s.e[0] * u0 + t.s.e[1] * u1 + t.s.e[2] * u2 + t.s.e[3] * u3;
        const double sc = at + tol.rel * std::max(std::fabs(x[i][l]), std::fabs(yn[i][l]));
        err[l] += (d / sc) * (d / sc);
      }
    }
    stats.lane_steps += W;
    for (int l = 0; l < W; ++l) {
      if (cell[l] < 0) continue;
      const double e = std::sqrt(err[l] / neq);
      const bool ok = e <= 1.0;                           // false for NaN
      double fac = std::isfinite(e) ? 0.9 * std::cbrt(1.0 / std::max(e, 1e-6)) : 0.1;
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
      const bool full = hl[l] >= keep[l] * (1 - 1e-12);   // this step was not shortened to end at dt
      left[l] -= hl[l];
      const double want = hl[l] * (grew[l] ? fac : std::min(fac, 1.0));
      if (full || want < keep[l]) keep[l] = want;
      grew[l] = true;
      if (left[l] <= 1e-12 * dt) {
        double* out = y + cell[l] * neq;
        for (int i = 0; i < n; ++i) out[i] = std::max(x[i][l], 0.0);
        out[n] = x[n][l];
        h[cell[l]] = keep[l];
        if (steps) steps[cell[l]] = count[l];
        --active;
        load(l);
      } else {
        hl[l] = std::min(keep[l], left[l]);
      }
    }
  }
}

}  // namespace cf2d::chemistry
