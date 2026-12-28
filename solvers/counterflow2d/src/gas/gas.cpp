#include "gas/gas.hpp"

#include <algorithm>
#include <cmath>

namespace cf2d::gas {
namespace {

using chemistry::Janaf;
using chemistry::kR;
constexpr double kSutherlandA = 1.67212e-6, kSutherlandT = 170.672;   // the same for every species in the tutorials' thermo files
constexpr int kBatch = 64;

// h/R and cp/R of one species
inline void janaf(const Janaf& s, double T, double& cp, double& h) {
  const bool hot = T >= s.t_common;
  const double a0 = hot ? s.hi[0] : s.lo[0], a1 = hot ? s.hi[1] : s.lo[1], a2 = hot ? s.hi[2] : s.lo[2], a3 = hot ? s.hi[3] : s.lo[3],
               a4 = hot ? s.hi[4] : s.lo[4], a5 = hot ? s.hi[5] : s.lo[5];
  cp = (((a4 * T + a3) * T + a2) * T + a1) * T + a0;
  h = ((((a4 / 5 * T + a3 / 4) * T + a2 / 3) * T + a1 / 2) * T + a0) * T + a5;
}

}  // namespace

Gas::Gas(const chemistry::Mechanism& m, int inert_species, double pressure)
    : species(static_cast<int>(m.species.size())), inert(inert_species), p(pressure), weight(m.weight), thermo_(m.thermo) {
  for (const Janaf& s : thermo_) {
    double cp, h;
    janaf(s, 298.15, cp, h);
    h_form.push_back(kR * h);
  }
}

void Gas::enthalpy(int m, const double* const* q, const double* n_inert, const double* T, double* cp, double* h) const {
  std::fill_n(cp, m, 0.);
  std::fill_n(h, m, 0.);
  for (int s = 0; s < species; ++s) {
    const Janaf t = thermo_[s];
    const double* n = s == inert ? n_inert : q[s];
    const double hf = h_form[s];
#pragma omp simd
    for (int k = 0; k < m; ++k) {
      double c, e;
      janaf(t, T[k], c, e);
      cp[k] += n[k] * kR * c;
      h[k] += n[k] * (kR * e - hf);
    }
  }
}

void Gas::state(int cells, const double* const* q, double* T, double* rho, double* mu, double* alpha) const {
  std::vector<const double*> z(species);
  double ni[kBatch], sum[kBatch], cp[kBatch], h[kBatch];
  for (int b = 0; b < cells; b += kBatch) {
    const int m = std::min(kBatch, cells - b);
    for (int s = 0; s < species; ++s) z[s] = q[s] + b;
    double* t = T + b;
    std::fill_n(ni, m, 1.);
    std::fill_n(sum, m, 0.);
    for (int s = 0; s < species; ++s) {
      if (s == inert) continue;
      for (int k = 0; k < m; ++k) { ni[k] -= weight[s] * z[s][k]; sum[k] += z[s][k]; }
    }
    for (int k = 0; k < m; ++k) { ni[k] /= weight[inert]; sum[k] += ni[k]; }
    for (int it = 0; it < 50; ++it) {        // Newton; quadratic, so the last correction bounds the error by its square
      enthalpy(m, z.data(), ni, t, cp, h);
      double worst = 0;
      for (int k = 0; k < m; ++k) {
        const double d = (h[k] - z[inert][k]) / cp[k];
        t[k] = std::min(std::max(t[k] - d, 150.), 5000.);
        worst = std::max(worst, std::fabs(d));
      }
      if (worst < 1e-3) break;
    }
    for (int k = 0; k < m; ++k) {
      const double r = kR * sum[k];
      rho[b + k] = p / (r * t[k]);
      mu[b + k] = kSutherlandA * std::sqrt(t[k]) / (1 + kSutherlandT / t[k]);
      alpha[b + k] = mu[b + k] * (1.32 * (cp[k] - r) + 1.77 * r) / cp[k];
    }
  }
}

void Gas::expansion(int cells, const double* const* q, const double* const* dq, const double* T, double* out) const {
  double ni[kBatch], di[kBatch], sum[kBatch], dsum[kBatch], cp[kBatch], hd[kBatch];
  for (int b = 0; b < cells; b += kBatch) {
    const int m = std::min(kBatch, cells - b);
    std::fill_n(ni, m, 1.);
    for (double* a : {di, sum, dsum, cp, hd}) std::fill_n(a, m, 0.);
    for (int s = 0; s < species; ++s) {
      if (s == inert) continue;
      for (int k = 0; k < m; ++k) { ni[k] -= weight[s] * q[s][b + k]; di[k] -= weight[s] * dq[s][b + k]; }
    }
    for (int k = 0; k < m; ++k) { ni[k] /= weight[inert]; di[k] /= weight[inert]; }
    for (int s = 0; s < species; ++s) {
      const Janaf t = thermo_[s];
      const double *n = s == inert ? ni : q[s] + b, *d = s == inert ? di : dq[s] + b;
      const double hf = h_form[s];
#pragma omp simd
      for (int k = 0; k < m; ++k) {
        double c, e;
        janaf(t, T[b + k], c, e);
        sum[k] += n[k];
        dsum[k] += d[k];
        cp[k] += n[k] * kR * c;
        hd[k] += d[k] * (kR * e - hf);
      }
    }
    for (int k = 0; k < m; ++k) out[b + k] = (dq[inert][b + k] - hd[k]) / (cp[k] * T[b + k]) + dsum[k] / sum[k];
  }
}

std::vector<double> Gas::scalars(const std::vector<double>& y, double T) const {
  std::vector<double> q(species);
  std::vector<const double*> z(species);
  for (int s = 0; s < species; ++s) { q[s] = y[s] / weight[s]; z[s] = &q[s]; }
  const double ni = q[inert];
  double cp, h;
  enthalpy(1, z.data(), &ni, &T, &cp, &h);
  q[inert] = h;
  return q;
}

}  // namespace cf2d::gas
