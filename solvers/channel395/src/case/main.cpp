// channel395: the turbulent channel at Re_tau = 395 (notes/08). Runs the
// solver, logs the flow, accumulates statistics, writes restart files.
//
//   mpirun -n 4 build/channel395 -init foam:case/U_foam.bin -steps 10000 -out run/a
//
// Options (defaults in brackets):
//   -grid FILE     mesh from tools/make_grid.py [case/grid.dat]
//   -dims PY,PZ    ranks across y and z [chosen by MPI]
//   -dt X          time step [0.2]
//   -steps N       steps in this run [5000]
//   -les 0|1       WALE eddy viscosity [1]
//   -init SPEC     laminar | foam:FILE (cell-centred U from tools/foam_to_raw.py)
//                  | restart:FILE (written by this program) [laminar]
//   -noise A       laminar start: random perturbation, fraction of Ubar [0.3]
//   -stats N0      accumulate statistics after step N0 of this run [steps/2]
//   -every M       sample statistics every M steps [10]
//   -log L         print a log line every L steps [50]
//   -save S        restart file + statistics every S steps, and at the end [1000]
//   -out DIR       output folder [run]
// Output in DIR: restart.bin (+ restart.txt: time, step), profiles.dat, timing.txt.
#include <mpi.h>
#include <sys/stat.h>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <string>
#include "../core/comm.hpp"
#include "../core/fieldio.hpp"
#include "channel.hpp"
#include "stats.hpp"

using core::Decomp;
using core::Field;

namespace {

struct Opts {
    std::string grid = "case/grid.dat", init = "laminar", out = "run";
    int py = 0, pz = 0;
    double dt = 0.2, noise = 0.3;
    long steps = 5000, statsStart = -1, every = 10, log = 50, save = 1000;
    bool les = true;
};

bool parse(int argc, char** argv, Opts& o) {
    for (int a = 1; a < argc; ++a) {
        const std::string k = argv[a];
        if (a + 1 >= argc) return false;
        const char* v = argv[++a];
        if (k == "-grid") o.grid = v;
        else if (k == "-dims") { if (std::sscanf(v, "%d,%d", &o.py, &o.pz) != 2) return false; }
        else if (k == "-dt") o.dt = std::atof(v);
        else if (k == "-steps") o.steps = std::atol(v);
        else if (k == "-les") o.les = std::atoi(v) != 0;
        else if (k == "-init") o.init = v;
        else if (k == "-noise") o.noise = std::atof(v);
        else if (k == "-stats") o.statsStart = std::atol(v);
        else if (k == "-every") o.every = std::max(1L, std::atol(v));
        else if (k == "-log") o.log = std::max(1L, std::atol(v));
        else if (k == "-save") o.save = std::max(1L, std::atol(v));
        else if (k == "-out") o.out = v;
        else return false;
    }
    if (o.statsStart < 0) o.statsStart = o.steps / 2;
    return true;
}

// Deterministic noise in [-1, 1) from the global index: the same field on any
// number of ranks.
double noise(int gi, int gj, int gk, int comp) {
    uint64_t h = uint64_t(gi) * 0x9E3779B97F4A7C15ull ^ uint64_t(gj) * 0xC2B2AE3D27D4EB4Full ^
                 uint64_t(gk) * 0x165667B19E3779F9ull ^ uint64_t(comp + 1) * 0xD6E8FEB86659FD93ull;
    h ^= h >> 33; h *= 0xFF51AFD7ED558CCDull; h ^= h >> 33;
    return double(h >> 11) / double(1ull << 53) * 2.0 - 1.0;
}

void saveRestart(const std::string& dir, chan::Channel& c, const Decomp& d) {
    core::writeFields(dir + "/restart.bin", {&c.U[0], &c.U[1], &c.U[2], &c.p}, d);
    if (d.rank == 0) {
        FILE* f = std::fopen((dir + "/restart.txt").c_str(), "w");
        if (f) {
            std::fprintf(f, "%.17g %ld\n", c.time(), c.steps());
            std::fclose(f);
        }
    }
}

int run(int argc, char** argv) {
    Opts o;
    int rank;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    if (!parse(argc, argv, o)) {
        if (rank == 0) std::fprintf(stderr, "bad options; see the header of src/case/main.cpp\n");
        return 2;
    }
    if (rank == 0) mkdir(o.out.c_str(), 0755);

    chan::Grid g = chan::readGrid(o.grid, MPI_COMM_WORLD);
    Decomp d = core::makeDecomp(MPI_COMM_WORLD, chan::sizes(g), {true, false, true}, {1, o.py, o.pz});
    chan::Params P;
    P.dt = o.dt;
    P.les = o.les;
    chan::Channel c(d, g, P);
    if (rank == 0)
        std::printf("channel395: mesh %d x %d x %d, ranks %d (process grid %d x %d x %d), dt %g, LES %s, init %s\n",
                    d.gn[0], d.gn[1], d.gn[2], d.size, d.dims[0], d.dims[1], d.dims[2], P.dt, P.les ? "WALE" : "off",
                    o.init.c_str());

    // Initial field.
    if (o.init == "laminar" || o.init.rfind("foam:", 0) == 0) {
        Field Uc(d.n), Vc(d.n), Wc(d.n);
        if (o.init == "laminar") {
            const double A = o.noise * P.Ubar;
            auto f = [&](int comp) {
                return [&, comp](int i, int j, int k) {
                    const double y = c.yc(j);
                    const double base = comp == 0 ? 1.5 * P.Ubar * y * (2 - y) : 0.0;
                    // Perturbation vanishing at the walls, strongest near them.
                    return base + A * y * (2 - y) * noise(d.off[0] + i, d.off[1] + j, d.off[2] + k, comp);
                };
            };
            Uc.setInterior(f(0));
            Vc.setInterior(f(1));
            Wc.setInterior(f(2));
        } else {
            core::readFields(o.init.substr(5), {&Uc, &Vc, &Wc}, d);
        }
        c.setFromCentres(Uc, Vc, Wc);
    } else if (o.init.rfind("restart:", 0) == 0) {
        const std::string file = o.init.substr(8);
        core::readFields(file, {&c.U[0], &c.U[1], &c.U[2], &c.p}, d);
        // readFields fills interiors only. The first substep reads p's face ghosts (pressure
        // gradient across the periodic x wrap and rank boundaries), so fill them now (A-001).
        core::exchange({&c.p}, d);
        double t = 0;
        long n = 0;
        if (rank == 0) {
            std::string txt = file.substr(0, file.size() - 4) + ".txt";
            FILE* f = std::fopen(txt.c_str(), "r");
            if (!f || std::fscanf(f, "%lf %ld", &t, &n) != 2) std::fprintf(stderr, "warning: no %s, clock starts at 0\n", txt.c_str());
            if (f) std::fclose(f);
        }
        MPI_Bcast(&t, 1, MPI_DOUBLE, 0, d.comm);
        MPI_Bcast(&n, 1, MPI_LONG, 0, d.comm);
        c.setClock(t, n);
    } else {
        if (rank == 0) std::fprintf(stderr, "unknown -init %s\n", o.init.c_str());
        return 2;
    }
    {
        const double b = c.bulk(), dv = c.maxDiv(), cf = c.cfl();
        if (rank == 0) std::printf("initial: bulk %.6f  max|div| %.2e  CFL %.3f\n", b, dv, cf);
    }

    chan::Stats st(d, g);
    double tStats = -1;
    const core::CommStats c0 = core::stats;
    c.timers = chan::Timers{};
    double tLoop = 0, fLog = 0;
    long nLog = 0;
    if (rank == 0)
        std::printf("%8s %10s %6s %10s %11s %9s %9s %9s %8s\n", "step", "time", "CFL", "bulk", "force", "utau_f",
                    "utau_w", "max|div|", "ms/step");
    double tLast = MPI_Wtime();
    for (long n = 1; n <= o.steps; ++n) {
        const double t0 = MPI_Wtime();
        c.step();
        tLoop += MPI_Wtime() - t0;
        fLog += c.force();
        ++nLog;
        if (n > o.statsStart) {
            if (tStats < 0) tStats = c.time() - P.dt;
            st.addForce(c.force());
            if ((n - o.statsStart) % o.every == 0) st.sample(c);
        }
        if (n % o.log == 0 || n == o.steps) {
            const double cf = c.cfl(), b = c.bulk(), dv = c.maxDiv();
            c.fillGhosts();
            const double tw = c.wallShear();
            const double now = MPI_Wtime();
            if (rank == 0)
                std::printf("%8ld %10.2f %6.3f %10.7f %11.4e %9.6f %9.6f %9.2e %8.2f\n", c.steps(), c.time(), cf, b,
                            fLog / nLog, std::sqrt(std::max(0.0, fLog / nLog)), std::sqrt(std::fabs(tw)), dv,
                            1e3 * (now - tLast) / nLog);
            std::fflush(stdout);
            tLast = now;
            fLog = 0;
            nLog = 0;
            if (!(cf < 5.0)) {
                if (rank == 0) std::printf("CFL %.3g: unstable, stopping\n", cf);
                return 3;
            }
        }
        if (n % o.save == 0 || n == o.steps) {
            saveRestart(o.out, c, d);
            if (st.samples() > 0) st.write(o.out + "/profiles.dat", c, tStats);
        }
    }

    // Timing and communication summary (max over ranks for times).
    double tm[6] = {tLoop, c.timers.rhs, c.timers.solve, c.timers.halo, c.timers.nut, c.timers.other};
    MPI_Allreduce(MPI_IN_PLACE, tm, 6, MPI_DOUBLE, MPI_MAX, d.comm);
    const core::CommStats& s = core::stats;
    const double ns = double(std::max(1L, o.steps));
    if (rank == 0) {
        char buf[2000];
        std::snprintf(buf, sizeof buf,
                      "ranks %d (process grid %d x %d x %d), mesh %d x %d x %d, %ld steps, LES %s\n"
                      "time per step: %.3f ms   (rhs %.3f, pressure solve %.3f, halos %.3f, nu_t %.3f, update %.3f; "
                      "max over ranks)\n"
                      "per step, rank 0: %.1f halo exchanges, %.1f messages, %.1f kB sent in halos; %.1f all-to-alls "
                      "(%.1f kB); %.1f global reductions (including logging)\n",
                      d.size, d.dims[0], d.dims[1], d.dims[2], d.gn[0], d.gn[1], d.gn[2], o.steps, P.les ? "on" : "off",
                      1e3 * tm[0] / ns, 1e3 * tm[1] / ns, 1e3 * tm[2] / ns, 1e3 * tm[3] / ns, 1e3 * tm[4] / ns,
                      1e3 * tm[5] / ns, (s.haloCalls - c0.haloCalls) / ns, (s.haloMsgs - c0.haloMsgs) / ns,
                      (s.haloBytes - c0.haloBytes) / ns / 1e3, (s.alltoalls - c0.alltoalls) / ns,
                      (s.alltoallBytes - c0.alltoallBytes) / ns / 1e3, (s.allreduces - c0.allreduces) / ns);
        std::fputs(buf, stdout);
        FILE* f = std::fopen((o.out + "/timing.txt").c_str(), "w");
        if (f) {
            std::fputs(buf, f);
            std::fclose(f);
        }
    }
    return 0;
}

}  // namespace

int main(int argc, char** argv) {
    MPI_Init(&argc, &argv);
    const int rc = run(argc, argv);
    MPI_Finalize();
    return rc;
}
