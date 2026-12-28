// The gas of the flow solver: density, temperature and transport from the scalars, in rows of cells. OpenFOAM's model (cases/counterflow2d/README.md).
#pragma once
#include <vector>

#include "chemistry/mechanism.hpp"

namespace cf2d::gas {

// The scalars q[0..species): moles per mass n_s = Y_s/W_s [kmol/kg], except that the slot of the inert species holds the sensible
// enthalpy h [J/kg]. The inert follows from sum(Y) = 1. Everything is at the constant pressure p.
class Gas {
 public:
  Gas(const chemistry::Mechanism& m, int inert, double pressure);
  const int species, inert;
  const double p;
  std::vector<double> weight, h_form;        // kg/kmol; formation enthalpy at 298.15 K, J/kmol

  // For m cells, q[s][k]. T: first guess in, temperature out [K]. alpha = kappa/cp and mu in kg/(m s), rho in kg/m^3.
  void state(int m, const double* const* q, double* T, double* rho, double* mu, double* alpha) const;
  // Rate of expansion of the moving gas, -D(ln rho)/Dt [1/s], from the material rates dq of the scalars.
  void expansion(int m, const double* const* q, const double* const* dq, const double* T, double* s) const;
  // The scalars of a gas given by mass fractions and temperature.
  std::vector<double> scalars(const std::vector<double>& mass_fraction, double T) const;

 private:
  // cp and sensible enthalpy of the mixture at T, per kg, added up over the species
  void enthalpy(int m, const double* const* q, const double* n_inert, const double* T, double* cp, double* h) const;
  std::vector<chemistry::Janaf> thermo_;
};

}  // namespace cf2d::gas
