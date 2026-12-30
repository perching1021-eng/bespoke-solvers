// counterflow2d CONFIG [CONFIG or key=value ...]   Later settings win. See config/one-reaction.ini for the keys.
#include <mpi.h>
#include <sys/stat.h>

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <map>
#include <sstream>
#include <string>

#include "flow/solver.hpp"

using namespace cf2d;

namespace {

struct Config {
  std::map<std::string, std::string> v;
  bool complete = false;                     // the first file names every setting; after it, an unknown one is a typing error
  void set(const std::string& line) {
    const std::string s = line.substr(0, line.find('#'));
    const size_t e = s.find('=');
    if (e == std::string::npos) return;
    auto trim = [](std::string x) { x.erase(0, x.find_first_not_of(" \t")); x.erase(x.find_last_not_of(" \t\r") + 1); return x; };
    const std::string k = trim(s.substr(0, e));
    if (complete && !v.count(k)) grid::fatal(("unknown setting " + k).c_str());
    v[k] = trim(s.substr(e + 1));
  }
  std::string text(const std::string& k) const {
    const auto it = v.find(k);
    if (it == v.end()) grid::fatal(("missing setting " + k).c_str());
    return it->second;
  }
  double number(const std::string& k) const { return std::stod(text(k)); }
  std::vector<double> list(const std::string& k) const {
    std::istringstream in(text(k));
    std::vector<double> r;
    for (double x; in >> x;) r.push_back(x);
    return r;
  }
};

// "O2 0.23 N2 0.77" -> mass fractions
flow::Stream stream(const Config& c, const std::string& name, const chemistry::Mechanism& m) {
  flow::Stream s;
  s.mass_fraction.assign(m.species.size(), 0);
  std::istringstream in(c.text(name));
  double y;
  for (std::string sp; in >> sp >> y;) s.mass_fraction[m.index(sp)] = y;
  s.temperature = c.number(name + "_temperature");
  if (name != "outlet") s.velocity = c.number(name + "_velocity");
  return s;
}

// Cell values of the whole mesh on rank 0, row by row
std::vector<double> gather(const grid::Block& b, const std::vector<double>& mine) {
  const int me[4] = {b.x0, b.y0, b.nx, b.ny}, n = b.nx * b.ny;
  std::vector<int> all(4 * b.ranks), count(b.ranks), offset(b.ranks);
  MPI_Gather(me, 4, MPI_INT, all.data(), 4, MPI_INT, 0, b.comm);
  for (int r = 0, o = 0; r < b.ranks; ++r) { count[r] = all[4 * r + 2] * all[4 * r + 3]; offset[r] = o; o += count[r]; }
  std::vector<double> flat(b.rank ? 0 : size_t(b.gnx) * b.gny), out(flat.size());
  MPI_Gatherv(mine.data(), n, MPI_DOUBLE, flat.data(), count.data(), offset.data(), MPI_DOUBLE, 0, b.comm);
  if (b.rank == 0)
    for (int r = 0; r < b.ranks; ++r)
      for (int j = 0; j < all[4 * r + 3]; ++j)
        std::copy_n(&flat[offset[r] + j * all[4 * r + 2]], all[4 * r + 2], &out[size_t(all[4 * r + 1] + j) * b.gnx + all[4 * r]]);
  return out;
}

// A snapshot in OpenFOAM's ascii format, so that one tool (cases/counterflow2d/openfoam/compare_levels.py) reads both codes.
void write(const flow::Solver& s, const grid::Block& b, const chemistry::Mechanism& m, const std::string& out, const std::string& time) {
  const std::string dir = out + "/" + time;
  if (b.rank == 0) {
    for (const std::string& d : {out, dir, out + "/system"}) mkdir(d.c_str(), 0755);
    std::ofstream(out + "/system/blockMeshDict") << "(" << b.gnx << " " << b.gny << " 1)\n";
  }
  const int n = b.size(), inert = s.gas.inert;
  auto field = [&](const std::string& name, auto value, auto second, bool vector) {
    std::vector<double> x, y;
    for (int j = 0; j < b.ny; ++j)
      for (int i = 0; i < b.nx; ++i) { x.push_back(value(b.at(i, j))); if (vector) y.push_back(second(b.at(i, j))); }
    x = gather(b, x);
    if (vector) y = gather(b, y);
    if (b.rank) return;
    FILE* f = std::fopen((dir + "/" + name).c_str(), "w");
    if (!f) grid::fatal("cannot write a snapshot");
    std::fprintf(f, "internalField   nonuniform List<%s>\n%zu\n(\n", vector ? "vector" : "scalar", x.size());
    for (size_t k = 0; k < x.size(); ++k) vector ? std::fprintf(f, "(%.12g %.12g 0)\n", x[k], y[k]) : std::fprintf(f, "%.12g\n", x[k]);
    std::fprintf(f, ")\n;\n");
    std::fclose(f);
  };
  auto none = [](int) { return 0.; };
  for (int a = 0; a < s.gas.species; ++a)
    if (a != inert) field(m.species[a], [&](int k) { return s.q[size_t(a) * n + k] * s.gas.weight[a]; }, none, false);
  field("T", [&](int k) { return s.T[k]; }, none, false);
  field("Qdot", [&](int k) { return s.rate[size_t(inert) * n + k] * s.prop[k]; }, none, false);
  field("U", [&](int k) { return 0.5 * (s.w[k] + s.w[k + 1]); }, [&](int k) { return 0.5 * (s.w[n + k] + s.w[n + k + b.row()]); }, true);
}

}  // namespace

int main(int argc, char** argv) {
  MPI_Init(&argc, &argv);
  if (argc < 2) grid::fatal("usage: counterflow2d CONFIG [CONFIG or key=value ...]");
  {
    Config c;
    for (int a = 1; a < argc; ++a) {
      if (std::string(argv[a]).find('=') != std::string::npos) { c.set(argv[a]); continue; }
      std::ifstream in(argv[a]);
      if (!in) grid::fatal((std::string("cannot open the configuration ") + argv[a]).c_str());
      for (std::string line; std::getline(in, line);) c.set(line);
      c.complete = true;
    }

    const chemistry::Mechanism mech = chemistry::read_openfoam(c.text("reactions"), c.text("thermo"));
    grid::Block block(MPI_COMM_WORLD, int(c.number("nx")), int(c.number("ny")), int(c.number("px")), int(c.number("py")));
    flow::Problem prob;
    prob.fuel = stream(c, "fuel", mech);
    prob.air = stream(c, "air", mech);
    prob.outlet = stream(c, "outlet", mech);
    prob.t_start = c.number("t_start");
    flow::Numerics num;
    num.courant = c.number("courant");
    num.dt_max = c.number("dt_max");
    num.change = c.number("change");
    num.pressure_tol = c.number("pressure_tol");
    num.chemistry = {c.number("chem_rel"), c.number("chem_abs"), c.number("chem_abs_t"), int(c.number("chem_stages"))};
    num.mass_time = c.number("mass_time");
    num.keep_rate = c.number("keep_rate");
    num.keep_cold = c.number("keep_cold");
    num.cold = c.number("cold");
    num.balance = c.number("balance") != 0;
    num.elements = c.number("elements") != 0;
    num.scalar_cache = c.number("scalar_cache");
    flow::Solver s(block, mech, mech.index(c.text("inert")), prob, num);

    if (block.rank == 0) {                     // which solver and which settings: the scorer compares them between runs (ADR-0010)
      std::printf("COMMIT %s\nSETTINGS {", CF2D_COMMIT);
      const char* comma = "";
      for (const auto& [k, x] : c.v) { std::printf("%s\"%s\": \"%s\"", comma, k.c_str(), (k == "reactions" || k == "thermo" ? x.substr(x.rfind('/') + 1) : x).c_str()); comma = ", "; }
      std::puts("}");
    }

    const std::string out = c.text("out");
    const int every = int(c.number("report_every"));
    const double t0 = MPI_Wtime();
    double output = 0;
    long stages = 0, iterations = 0;
    // O-034: O34_DUMP file, times 1e-5 s * 1.15^n; O34_OUT file for the time steps taken
    FILE *dump = std::getenv("O34_DUMP") ? std::fopen(block.rank == 0 ? std::getenv("O34_DUMP") : "/dev/null", "wb") : nullptr;
    FILE *steps_out = std::getenv("O34_OUT") && block.rank == 0 ? std::fopen(std::getenv("O34_OUT"), "w") : nullptr;
    std::vector<double> at_list;
    if (std::getenv("O34_AT")) { std::istringstream in(std::getenv("O34_AT")); for (double x; in >> x;) at_list.push_back(x); }
    FILE *in_out = std::getenv("O34_IN") && block.rank == 0 ? std::fopen(std::getenv("O34_IN"), "w") : nullptr;
    const int split = std::getenv("O34_SPLIT") ? std::atoi(std::getenv("O34_SPLIT")) : 1;
    const double grow = 1.15;
    double next = 1e-5;
    double mass_worst = 0, mass_when = 0;
    std::vector<double> element_worst(mech.elements.size(), 0.), element_when(mech.elements.size(), 0.);
    for (const double stop : c.list("snapshots")) {
      while (s.t < stop - 1e-12) {
        const flow::Report& r = s.step(stop);
        stages += r.stages;
        if (steps_out && block.rank == 0) std::fprintf(steps_out, "%.17g\n", r.dt);
        if (std::getenv("O34_IN")) {                 // O-034: time, share of the south and north outlet with inflow, mean inflow velocity there
          double in[2] = {0, 0};
          for (int i = 0; i < block.nx; ++i) {
            const int n = block.size();
            if (block.south) { const double v = s.w[n + block.at(i, 0)]; if (v > 0) { in[0] += 1; in[1] += v; } }
            if (block.north) { const double v = s.w[n + block.at(i, block.ny)]; if (v < 0) { in[0] += 1; in[1] -= v; } }
          }
          MPI_Allreduce(MPI_IN_PLACE, in, 2, MPI_DOUBLE, MPI_SUM, block.comm);
          if (in_out) std::fprintf(in_out, "%.10g %.4f %.6g\n", s.t, in[0] / (2 * block.gnx), in[1] / (2 * block.gnx));
        }
        for (const double at : at_list)              // O-034: O34_AT, all fields at the steps just before and just after each time, without landing on it
          if ((s.t < at && s.t + 1.25 * r.dt >= at) || (s.t >= at && s.t - r.dt < at)) { char x[32]; std::snprintf(x, sizeof x, "%.9f", s.t); write(s, block, mech, out, x); }
        // O-034: T, u, v after the first step that reaches each time of O34_DUMP (after whole steps only, if they are split)
        if (dump && s.steps % split == 0 && s.t >= next - 1e-12) {
          const int n = block.size();
          std::vector<double> x[3];
          for (int j = 0; j < block.ny; ++j)
            for (int i = 0; i < block.nx; ++i) { const int k = block.at(i, j); x[0].push_back(s.T[k]); x[1].push_back(0.5 * (s.w[k] + s.w[k + 1])); x[2].push_back(0.5 * (s.w[n + k] + s.w[n + k + block.row()])); }
          if (block.rank == 0) std::fwrite(&s.t, sizeof(double), 1, dump);
          for (auto& f : x) { f = gather(block, f); if (block.rank == 0) std::fwrite(f.data(), sizeof(double), f.size(), dump); }
          while (next <= s.t + 1e-12) next *= grow;
        }
        if (std::fabs(r.mass_error) > mass_worst) { mass_worst = std::fabs(r.mass_error); mass_when = s.t; }
        for (size_t e = 0; e < s.element_error.size(); ++e)
          if (std::fabs(s.element_error[e]) > std::fabs(element_worst[e])) { element_worst[e] = s.element_error[e]; element_when[e] = s.t; }
        iterations += r.iterations;
        if (block.rank == 0 && (s.steps % every == 0 || s.t >= stop - 1e-12))
          std::printf("%ld t %.6g dt %.3g Tmax %.2f heat %.3f mass-err %.2e stages %d its %d chem %.0f s\n", s.steps, s.t, r.dt, r.t_max, r.heat, r.mass_error, r.stages, r.iterations, s.seconds.chemistry);
        if (block.rank == 0 && !s.element_error.empty() && (s.steps % every == 0 || s.t >= stop - 1e-12)) {
          std::printf("ELEMENTS t %.6g", s.t);
          for (size_t e = 0; e < s.element_error.size(); ++e) std::printf(" %s %.2e", mech.elements[e].c_str(), s.element_error[e]);
          std::printf("\n");
        }
      }
      const double a = MPI_Wtime();
      char name[32];
      std::snprintf(name, sizeof name, "%g", stop);
      if (out != "none") write(s, block, mech, out, name);
      if (out != "none" && c.number("save_chemistry") != 0) s.save_chemistry = out + "/" + name + "/chemistry.txt";
      output += MPI_Wtime() - a;
    }
    if (dump) std::fclose(dump);
    if (steps_out) std::fclose(steps_out);
    if (in_out) std::fclose(in_out);
    if (block.rank == 0 && !s.element_error.empty()) {
      std::printf("LARGEST error of an element's total over all steps, over the mass of the gas:");
      for (size_t e = 0; e < element_worst.size(); ++e) std::printf(" %s %.2e at %.4g s;", mech.elements[e].c_str(), element_worst[e], element_when[e]);
      std::printf("\n");
    }
    double sec[5] = {s.seconds.chemistry, s.seconds.scalars, s.seconds.properties, s.seconds.momentum, s.seconds.pressure}, most[5];
    MPI_Reduce(sec, most, 5, MPI_DOUBLE, MPI_MAX, 0, MPI_COMM_WORLD);
    long w[5] = {s.work.cells, s.work.integrated, s.work.steps, s.work.rejected, s.work.lane_steps};
    MPI_Allreduce(MPI_IN_PLACE, w, 5, MPI_LONG, MPI_SUM, MPI_COMM_WORLD);
    double busy = s.seconds.kernel, slow = busy;
    MPI_Allreduce(MPI_IN_PLACE, &busy, 1, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
    MPI_Allreduce(MPI_IN_PLACE, &slow, 1, MPI_DOUBLE, MPI_MAX, MPI_COMM_WORLD);
    if (block.rank == 0)
      std::printf("CHEMISTRY cells integrated %.1f %%; steps per integrated cell %.2f, rejected %.2f, idle lanes %.1f %%; %.2f us per cell step; kernel %.1f s on the slowest rank, %.2f times the mean\n",
                  100. * w[1] / w[0], double(w[2]) / w[1], double(w[3]) / w[1], 100. * (1 - double(w[2] + w[3]) / w[4]), 1e6 * busy / (w[2] + w[3]), slow, slow * block.ranks / busy);
    double around[3] = {s.seconds.choose, s.seconds.pack, s.seconds.wait};
    MPI_Allreduce(MPI_IN_PLACE, around, 3, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
    if (block.rank == 0)
      std::printf("CHEMISTRY around the kernel, mean over ranks: choosing the cells %.2f s, packing %.2f s, moving work and waiting %.2f s\n",
                  around[0] / block.ranks, around[1] / block.ranks, around[2] / block.ranks);
    if (block.rank == 0)
      std::printf("END steps %ld ranks %d (%d x %d) wall %.3f s; slowest rank: chemistry %.3f scalars %.3f properties %.3f momentum %.3f pressure %.3f; output %.3f; per step: stages %.1f iterations %.1f; largest mass error %.2e at %.4g s\n",
                  s.steps, block.ranks, block.px, block.py, MPI_Wtime() - t0, most[0], most[1], most[2], most[3], most[4], output, double(stages) / s.steps, double(iterations) / s.steps, mass_worst, mass_when);
  }
  MPI_Finalize();
}
