// A gas-phase mechanism read from OpenFOAM's reactions and thermo files, as flat tables. Units: kmol, m^3, s, K, J.
#pragma once
#include <string>
#include <vector>

namespace cf2d::chemistry {

inline constexpr double kR = 8314.47;     // J/(kmol K), OpenFOAM's RR
inline constexpr double kPstd = 1e5;      // Pa, OpenFOAM's Pstd (CHEMKIN uses 1 atm)

struct Janaf {
  double t_common;
  double hi[7], lo[7];                    // cp/R = a0 + a1 T + ... ; a5: h, a6: s
};

struct Arrhenius {
  double ln_a = 0, beta = 0, ta = 0;      // k = exp(ln_a + beta ln T - ta/T)
};

enum class RateKind { arrhenius, third_body, lindemann, troe };

struct Reaction {
  RateKind kind = RateKind::arrhenius;
  bool reversible = true;
  std::vector<int> lhs, rhs;              // species, repeated by stoichiometric coefficient (integer in every mechanism we use)
  Arrhenius k;                            // the high-pressure limit for fall-off reactions
  Arrhenius k0;                           // fall-off only: the low-pressure limit
  double troe[4] = {0, 0, 0, 0};          // alpha, T***, T*, T**
  std::vector<double> efficiency;         // third-body efficiency per species (empty if none)
};

struct Mechanism {
  std::vector<std::string> species;
  std::vector<double> weight;             // kg/kmol
  std::vector<Janaf> thermo;
  std::vector<Reaction> reactions;
  std::vector<std::string> elements;      // empty if the thermo file does not give the elements of every species
  std::vector<double> element_mass;       // [species][element]: the element's share of the species' mass
  int index(const std::string& name) const;
};

Mechanism read_openfoam(const std::string& reactions_file, const std::string& thermo_file);

}  // namespace cf2d::chemistry
