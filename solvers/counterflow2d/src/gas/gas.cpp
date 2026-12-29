#include "gas/gas.hpp"

#include <algorithm>
#include <cmath>

#include "chemistry/simd_math.hpp"

namespace cf2d::gas {
namespace {

using chemistry::Janaf;
using chemistry::kR;
constexpr double kSutherlandA = 1.67212e-6, kSutherlandT = 170.672;   // the same for every species in the tutorials' thermo files
constexpr int kBatch = 64;

// Coefficients of cp/R and h/R of a mixture, summed over its species, for a batch of cells. The sum is done once per cell; a value at some T then costs
// as much as for one species.
struct Mixture {
  double a[6][kBatch];

  explicit Mixture(int m) { for (auto& c : a) std::fill_n(c, m, 0.); }
  // n: moles per mass of species s. T decides which of its two ranges holds. hf: its formation enthalpy over R.
  void add(const Janaf& s, double hf, int m, const double* n, const double* T) {
    const double t0 = s.t_common, *hi = s.hi, *lo = s.lo;
    const double h0 = hi[0], h1 = hi[1], h2 = hi[2], h3 = hi[3], h4 = hi[4], h5 = hi[5] - hf, l0 = lo[0], l1 = lo[1], l2 = lo[2], l3 = lo[3], l4 = lo[4], l5 = lo[5] - hf;
#pragma omp simd
    for (int k = 0; k < m; ++k) {
      const bool hot = T[k] >= t0;
      a[0][k] += n[k] * (hot ? h0 : l0);
      a[1][k] += n[k] * (hot ? h1 : l1);
      a[2][k] += n[k] * (hot ? h2 : l2);
      a[3][k] += n[k] * (hot ? h3 : l3);
      a[4][k] += n[k] * (hot ? h4 : l4);
      a[5][k] += n[k] * (hot ? h5 : l5);
    }
  }
  double cp(int k, double T) const { return kR * ((((a[4][k] * T + a[3][k]) * T + a[2][k]) * T + a[1][k]) * T + a[0][k]); }
  double h(int k, double T) const {          // sensible
    return kR * (((((a[4][k] * (1. / 5) * T + a[3][k] * (1. / 4)) * T + a[2][k] * (1. / 3)) * T + a[1][k] * (1. / 2)) * T + a[0][k]) * T + a[5][k]);
  }
};

}  // namespace

Gas::Gas(const chemistry::Mechanism& m, int inert_species, double pressure)
    : species(static_cast<int>(m.species.size())), inert(inert_species), p(pressure), weight(m.weight), thermo_(m.thermo) {
  const double one = 1, T = 298.15;
  for (const Janaf& s : thermo_) {
    Mixture x(1);
    x.add(s, 0, 1, &one, &T);
    h_form.push_back(x.h(0, T));
    breaks_.push_back(s.t_common);
  }
  std::sort(breaks_.begin(), breaks_.end());
  breaks_.erase(std::unique(breaks_.begin(), breaks_.end()), breaks_.end());
}

void Gas::state(int cells, const double* const* q, double* T, double* rho, double* mu, double* alpha, double* cp) const {
  double ni[kBatch], sum[kBatch], from[kBatch];
  for (int b = 0; b < cells; b += kBatch) {
    const int m = std::min(kBatch, cells - b);
    double *t = T + b, *c = cp + b;
    const double* h = q[inert] + b;
    bool again = true;
    for (int pass = 0; again && pass < 4; ++pass) {   // a cell on the edge of a range could change sides for ever; the ranges meet there
      std::copy_n(t, m, from);
      std::fill_n(ni, m, 1.);
      std::fill_n(sum, m, 0.);
      Mixture x(m);
      for (int s = 0; s < species; ++s) {
        if (s == inert) continue;
        const double *n = q[s] + b, w = weight[s];
#pragma omp simd
        for (int k = 0; k < m; ++k) { ni[k] -= w * n[k]; sum[k] += n[k]; }
        x.add(thermo_[s], h_form[s] / kR, m, n, from);
      }
      for (int k = 0; k < m; ++k) { ni[k] /= weight[inert]; sum[k] += ni[k]; }
      x.add(thermo_[inert], h_form[inert] / kR, m, ni, from);
      for (int it = 0; it < 50; ++it) {      // Newton; quadratic, so the last correction bounds the error by its square
        double worst = 0;
#pragma omp simd reduction(max : worst)
        for (int k = 0; k < m; ++k) {
          const double d = (x.h(k, t[k]) - h[k]) / x.cp(k, t[k]);
          const double next = chemistry::vmax(t[k] - d, 150.);
          t[k] = next < 5000. ? next : 5000.;
          worst = chemistry::vmax(worst, std::fabs(d));
        }
        if (worst < 1e-3) break;
      }
      again = false;
      for (const double e : breaks_)
        for (int k = 0; k < m; ++k) again |= (from[k] >= e) != (t[k] >= e);
#pragma omp simd
      for (int k = 0; k < m; ++k) c[k] = x.cp(k, t[k]);
    }
    for (int k = 0; k < m; ++k) {
      const double r = kR * sum[k];
      rho[b + k] = p / (r * t[k]);
      mu[b + k] = kSutherlandA * std::sqrt(t[k]) / (1 + kSutherlandT / t[k]);
      alpha[b + k] = mu[b + k] * (1.32 * (c[k] - r) + 1.77 * r) / c[k];
    }
  }
}

void Gas::expansion(int cells, const double* const* dq, const double* T, const double* rho, const double* cp, double* out) const {
  double di[kBatch], dsum[kBatch];
  for (int b = 0; b < cells; b += kBatch) {
    const int m = std::min(kBatch, cells - b);
    const double* t = T + b;
    std::fill_n(di, m, 0.);
    std::fill_n(dsum, m, 0.);
    Mixture x(m);                            // of the rates: its enthalpy is the sum of h_s Dn_s/Dt
    for (int s = 0; s < species; ++s) {
      if (s == inert) continue;
      const double *d = dq[s] + b, w = weight[s];
#pragma omp simd
      for (int k = 0; k < m; ++k) { di[k] -= w * d[k]; dsum[k] += d[k]; }
      x.add(thermo_[s], h_form[s] / kR, m, d, t);
    }
    for (int k = 0; k < m; ++k) { di[k] /= weight[inert]; dsum[k] += di[k]; }
    x.add(thermo_[inert], h_form[inert] / kR, m, di, t);
#pragma omp simd
    for (int k = 0; k < m; ++k) out[b + k] = (dq[inert][b + k] - x.h(k, t[k])) / (cp[b + k] * t[k]) + dsum[k] * kR * rho[b + k] * t[k] / p;
  }
}

std::vector<double> Gas::scalars(const std::vector<double>& y, double T) const {
  std::vector<double> q(species);
  Mixture x(1);
  for (int s = 0; s < species; ++s) {
    q[s] = y[s] / weight[s];
    x.add(thermo_[s], h_form[s] / kR, 1, &q[s], &T);
  }
  q[inert] = x.h(0, T);
  return q;
}

}  // namespace cf2d::gas
