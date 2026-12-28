#include "chemistry/mechanism.hpp"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <map>
#include <sstream>

namespace cf2d::chemistry {
namespace {

[[noreturn]] void fail(const std::string& what) {
  std::fprintf(stderr, "chemistry: %s\n", what.c_str());
  std::exit(1);
}

// An OpenFOAM dictionary, reduced to what these files use: words, "strings", lists as token vectors, and sub-dictionaries.
struct Dict {
  std::map<std::string, std::vector<std::string>> entry;
  std::vector<std::pair<std::string, Dict>> sub;
  const Dict& child(const std::string& name) const {
    for (const auto& s : sub)
      if (s.first == name) return s.second;
    fail("missing sub-dictionary " + name);
  }
  double number(const std::string& name) const {
    auto it = entry.find(name);
    if (it == entry.end() || it->second.empty()) fail("missing entry " + name);
    return std::stod(it->second[0]);
  }
};

std::vector<std::string> tokenize(const std::string& path) {
  std::ifstream in(path);
  if (!in) fail("cannot open " + path);
  std::stringstream ss;
  ss << in.rdbuf();
  const std::string s = ss.str();
  std::vector<std::string> tok;
  for (size_t i = 0; i < s.size();) {
    if (std::isspace(static_cast<unsigned char>(s[i]))) { ++i; continue; }
    if (s.compare(i, 2, "//") == 0) { i = std::min(s.find('\n', i), s.size()); continue; }
    if (s.compare(i, 2, "/*") == 0) { i = std::min(s.find("*/", i), s.size() - 2) + 2; continue; }
    if (s[i] == '"') { const size_t e = s.find('"', i + 1); tok.push_back(s.substr(i + 1, e - i - 1)); i = e + 1; continue; }
    if (s[i] == '{' || s[i] == '}' || s[i] == ';' || s[i] == '(' || s[i] == ')') { tok.emplace_back(1, s[i++]); continue; }
    size_t e = i;                         // a word; balanced parentheses belong to it, as in CH2(S)
    int depth = 0;
    while (e < s.size() && !std::isspace(static_cast<unsigned char>(s[e])) && s[e] != ';' && s[e] != '{' && s[e] != '}') {
      if (s[e] == '(') ++depth;
      if (s[e] == ')' && depth-- == 0) break;
      ++e;
    }
    tok.push_back(s.substr(i, e - i));
    i = e;
  }
  return tok;
}

Dict parse(const std::vector<std::string>& t, size_t& i) {
  Dict d;
  while (i < t.size() && t[i] != "}") {
    const std::string key = t[i++];
    if (key == ";") continue;
    if (i < t.size() && t[i] == "{") {
      ++i;
      d.sub.emplace_back(key, parse(t, i));
      ++i;
      continue;
    }
    std::vector<std::string> v;
    int depth = 0;
    while (i < t.size() && !(t[i] == ";" && depth == 0)) {
      if (t[i] == "(") ++depth;
      else if (t[i] == ")") --depth;
      else v.push_back(t[i]);
      ++i;
    }
    ++i;
    d.entry[key] = v;
  }
  return d;
}

Arrhenius arrhenius(const Dict& d) { return {std::log(d.number("A")), d.number("beta"), d.number("Ta")}; }

std::vector<int> side(const Mechanism& m, const std::string& text) {
  std::istringstream in(text);
  std::vector<int> out;
  for (std::string w; in >> w;) {
    if (w == "+") continue;
    size_t digits = 0;
    while (digits < w.size() && std::isdigit(static_cast<unsigned char>(w[digits]))) ++digits;
    out.insert(out.end(), digits ? std::stoi(w.substr(0, digits)) : 1, m.index(w.substr(digits)));
  }
  return out;
}

}  // namespace

int Mechanism::index(const std::string& name) const {
  const auto it = std::find(species.begin(), species.end(), name);
  if (it == species.end()) fail("unknown species " + name);
  return static_cast<int>(it - species.begin());
}

Mechanism read_openfoam(const std::string& reactions_file, const std::string& thermo_file) {
  size_t i = 0;
  const auto rt = tokenize(reactions_file);
  const Dict r = parse(rt, i);
  i = 0;
  const auto tt = tokenize(thermo_file);
  const Dict th = parse(tt, i);

  Mechanism m;
  m.species = r.entry.at("species");
  if (std::isdigit(static_cast<unsigned char>(m.species[0][0]))) m.species.erase(m.species.begin());  // "53 ( ... )"
  for (const auto& name : m.species) {
    const Dict& s = th.child(name);
    m.weight.push_back(s.child("specie").number("molWeight"));
    const Dict& c = s.child("thermodynamics");
    Janaf j;
    j.t_common = c.number("Tcommon");
    for (int k = 0; k < 7; ++k) {
      j.hi[k] = std::stod(c.entry.at("highCpCoeffs").at(k));
      j.lo[k] = std::stod(c.entry.at("lowCpCoeffs").at(k));
    }
    m.thermo.push_back(j);
  }

  // Elements, with OpenFOAM's atomic weights. A species' shares are scaled to add up to 1.
  static const std::map<std::string, double> atom{{"H", 1.00797}, {"C", 12.01115}, {"N", 14.0067}, {"O", 15.9994}, {"AR", 39.948}, {"HE", 4.0026}};
  std::map<std::string, int> column;
  std::vector<std::map<std::string, double>> made(m.species.size());
  bool known = true;
  for (size_t a = 0; a < m.species.size(); ++a) {
    double sum = 0;
    for (const auto& [name, d] : th.child(m.species[a]).sub) {
      if (name != "elements") continue;
      for (const auto& [e, count] : d.entry) {
        std::string upper = e;
        for (char& ch : upper) ch = static_cast<char>(std::toupper(static_cast<unsigned char>(ch)));
        if (count.empty() || !atom.count(upper)) { known = false; continue; }
        const double n = std::stod(count[0]);
        if (n == 0) continue;
        column.emplace(upper, 0);
        sum += made[a][upper] = n * atom.at(upper);
      }
    }
    if (std::fabs(sum / m.weight[a] - 1) > 1e-3) known = false;
    for (auto& [e, w] : made[a]) w /= sum;
  }
  if (known) {
    for (auto& [e, k] : column) { k = static_cast<int>(m.elements.size()); m.elements.push_back(e); }
    m.element_mass.assign(m.species.size() * m.elements.size(), 0.);
    for (size_t a = 0; a < m.species.size(); ++a)
      for (const auto& [e, w] : made[a]) m.element_mass[a * m.elements.size() + column.at(e)] = w;
  }

  for (const auto& [name, d] : r.child("reactions").sub) {
    const std::string type = d.entry.at("type").at(0), eq = d.entry.at("reaction").at(0);
    const size_t e = eq.find(" = ");
    Reaction q;
    q.reversible = type.rfind("irreversible", 0) != 0;
    q.lhs = side(m, eq.substr(0, e));
    q.rhs = side(m, eq.substr(e + 3));
    const Dict* body = nullptr;
    if (type.find("FallOff") != std::string::npos) {
      q.k = arrhenius(d.child("kInf"));
      q.k0 = arrhenius(d.child("k0"));
      q.kind = type.find("Troe") != std::string::npos ? RateKind::troe : RateKind::lindemann;
      if (q.kind == RateKind::troe) {
        const Dict& f = d.child("F");
        const char* key[4] = {"alpha", "Tsss", "Ts", "Tss"};
        for (int k = 0; k < 4; ++k) q.troe[k] = f.number(key[k]);
      }
      body = &d.child("thirdBodyEfficiencies");
    } else {
      q.k = arrhenius(d);
      if (type.find("hirdBody") != std::string::npos) { q.kind = RateKind::third_body; body = &d; }
      else if (type.find("ArrheniusReaction") == std::string::npos) fail("unsupported reaction type " + type);
    }
    if (body) {                           // coeffs N ((name eff) ...): the tokens are N, name, eff, name, eff, ...
      const auto& v = body->entry.at("coeffs");
      q.efficiency.assign(m.species.size(), 0.0);
      for (size_t k = v.size() % 2; k + 1 < v.size(); k += 2) q.efficiency[m.index(v[k])] = std::stod(v[k + 1]);
    }
    m.reactions.push_back(q);
  }
  return m;
}

}  // namespace cf2d::chemistry
