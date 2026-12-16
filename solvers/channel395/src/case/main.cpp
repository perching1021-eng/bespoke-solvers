// channel395: the turbulent channel at Re_tau = 395 (docs/design/channel395-v0.md). Runs the
// solver, logs the flow, accumulates statistics, writes restart files, profiles and run.json.
//
//   mpirun -n 4 build/channel395 -init foam:case/U_foam.bin -steps 10000 -out run/a
//   mpirun -n 4 build/channel395 -c my.ini --set time.dt=0.1 --out run/b
//
// Settings are config keys (ch395::core::Config: -c FILE, --set key=value). Every value used, defaults
// included, is written to run.json "config". The short options are aliases kept from the salvaged
// solver: "-dt 0.1" means "--set time.dt=0.1".
//   alias    key                default         meaning
//   -grid    io.grid            case/grid.dat   mesh from tools/make_grid.py
//            run.px             0 (auto)        ranks across x, poisson.solver=mg only (A-013): the grid is px x 1 x pz; with
//                                               run.dims auto and run.px 0 it is the cheapest by modelled compute + halo (A-028)
//   -dims    run.dims           auto            ranks across y and z: auto (cheapest valid grid by the communication model,
//                                               core/procgrid.hpp; A-003) | mpi (MPI_Dims_create) | PY,PZ (0 = MPI fills in)
//            run.grid_alpha_s   2e-6            auto's latency per message (s); hardware-dependent, so config (rule 10)
//            run.node_blocks    true            A-038: each node holds a compact block of the process grid (core::makeDecomp:
//                                               the tiling block with the fewest off-node neighbour messages); results bitwise the
//                                               same (Cartesian ranks keep their coordinates; only the process holding each changes);
//                                               one node holding the grid, or nodes of unequal size: MPI's default order
//            run.node_size      0               A-038: 0 = the real nodes (MPI_COMM_TYPE_SHARED); N = virtual nodes of N consecutive
//                                               ranks (exercises the mapping on one machine). With either key the log and run.json
//                                               give the off-node neighbour messages per exchange, this placement and MPI's default
//            run.grid_beta_s_per_byte 3.84e-9   auto's seconds per byte per rank (ranks per node / node bandwidth)
//            run.grid_mg_cell_s 2.5e-7          auto (mg): compute per cell per step (s) of core::MgComputeModel (A-028; rule 10)
//            run.grid_mg_fraction 0.49          auto (mg): share of the step the multigrid span stretches (A-028; rule 10)
//            run.grid_mg_row_cells 8            auto (mg): per-x-row cost in cells (A-028 grid pairs; rule 10)
//   -dt      time.dt            0.3             time step (A-006: stock 40x50x30 mesh only; OpenFOAM tutorial: 0.2)
//   -steps   time.steps         5000            steps in this run
//   -les     sgs.wale           1               WALE eddy viscosity (coefficients sgs.ck, sgs.cw)
//   -init    run.init           laminar         laminar | foam:FILE (cell-centred U from tools/foam_to_raw.py)
//                                               | restart:FILE (written by this program)
//   -noise   run.noise          0.3             laminar start: random perturbation, fraction of Ubulk
//   -stats   stats.start        steps/2         accumulate statistics after step N0 of this run
//   -every   stats.every        10              sample statistics every M steps
//   -log     run.log_every      50              log line every L steps
//   -save    io.save_every      1000            restart file + statistics every S steps, and at the end
//   (no alias) io.restart_sync true            A-056: flush restart.bin / restart.txt to storage before the rename
//   -warmup  run.warmup_steps   5               steps excluded from time_per_step_s and the timers
//   -out     --out              run             output folder
//   (no alias) case.nu 2e-5, case.Ubulk 0.1335 (held bulk velocity), sgs.ck 0.094, sgs.cw 0.325
//   (no alias) case.re_tau_target: metadata only, never read (the hold-out's target Re_tau; cases/channel395/grid_policy.py prints it
//              with case.Ubulk, and spec.json allows it). Accepted, and not in run.json "config" (which lists the keys read),
//              exactly as before A-066 refused unknown keys (A-066 follow-up)
//   (no alias) sgs.wale_simd true: WALE's nu_t by (j, k) rows under omp simd (A-034; rounding-level vs false, the scalar loop: A-035)
//   (no alias) momentum.reciprocal true: (A-049; default since 2026-12-14, the v8 headline's setting) the momentum rhs multiplies by
//              reciprocals of dx, dz, dy(j), h(j)
//              instead of dividing by them (48 divisions per cell per stage; rounding-level, <= 1 ulp per operation)
//   (no alias) projection.reciprocal true: (A-050; default since 2026-12-16, A-071, the v9 headline's setting) the same in the
//              divergence, the correction and the RK update's pressure gradient (10 divisions per cell per stage; rounding-level;
//              false restores the divisions)
//   (no alias) momentum.tendency_fp32 true: (A-046; default since 2026-12-16, A-071) stores the RK tendencies R_new, R_old in FP32;
//              the arithmetic stays FP64 (6e-8 relative error per increment dt R; momentum moves 48 of its ~184 B per cell-stage
//              fewer); false keeps them in FP64
//   (no alias) momentum.fused_stage true: (A-051; default since 2026-12-16, A-071) runs rhs and the RK update in one sweep over k
//              planes (R updated in place; FP64 tendencies: the same expressions; ~112 instead of ~184 B per cell-stage, 88 instead
//              of 136 with FP32 ones); false runs them as two sweeps
//   (no alias) time.cfl 0: > 0 makes dt adaptive, dt = time.cfl / max(|u|/dx + |v|/dy + |w|/dz), re-set every
//              time.cfl_every (1) steps of the global step count, capped at time.dt_max (1.0); time.dt is then
//              only the first step's dt. Statistics are then weighted by time. A-007: time.cfl 1.0 reproduces the
//              fixed dt 0.3 statistics on the stock mesh (a007-cfl1-0); 1.2 does not (a007-cfl1-2)
//   (no alias) time.pressure_stages all: all | last. last (O-016, Le & Moin 1991) projects only after the third RK3 stage,
//              stages 1-2 use the guess's pressure gradient explicitly: 1 Poisson solve (4 all-to-alls) per step instead of 3
//   (no alias) time.pressure_guess previous: previous | extrapolated | zero, the pressure the stages of a last step use:
//              p^n, p^n + r (p^n - p^(n-1)) (the first step of a run uses p^n, so a restart is not bitwise a continued run),
//              or 0. Ignored with all
//   (no alias) poisson.fftw_plan estimate: estimate | measure | patient | exhaustive (FFTW planning; estimate is
//              deterministic, the others need poisson.fftw_wisdom for bitwise reproducible runs; A-002)
//   (no alias) poisson.fftw_wisdom (none): FILE; read on rank 0 and broadcast if it exists, else written after planning
//   (no alias) poisson.solver fft: fft | mg. mg (A-012 prototype) solves the same operator by geometric multigrid with
//              halo exchanges only (core/poisson_mg.hpp); it needs a px x 1 x pz grid with Nx % px == 0 and Nz % pz == 0
//              (run.px and run.dims; auto: the least modelled compute + halo time, core::pickMgGrid: compute from the cells per
//              rank, the multigrid span (PoissonMG::spanRatio) and the x-row length; halo on the alpha/beta model; A-028)
//   (no alias) poisson.mg_tol 1e-6: relative residual to stop at (one all-reduce per cycle); 0: always poisson.mg_max_cycles
//   (no alias) poisson.mg_max_cycles 30: V-cycle cap (with mg_tol 0: the fixed count)
//   (no alias) poisson.mg_pre 2, poisson.mg_post 1: red-black y-line smoothing sweeps before / after the coarse correction
//   (no alias) poisson.mg_guess zero: zero | previous | scaled, the first iterate of each solve: 0 (the previous pressure),
//              the previous increment, or it x the ratio of the stage lengths a dt (A-012: previous is worse than zero)
//   (no alias) poisson.mg_cycle v: v | w;  poisson.mg_aniso 2: coarsen x or z only while its spacing is < this x the other's;
//              poisson.mg_max_factor 3: coarsening factors allowed (2, 3; 5 and 7 above that)
//   (no alias) poisson.mg_precision mixed: mixed | double. mixed (A-016): FP32 cycles on the correction, FP64 residual and
//              update; the default since ADR-0009 amendment 2 (A-024: the FP64 multigrid is bandwidth-bound out of cache)
//   (no alias) poisson.mg_timers false: per-kernel wall-time split of the multigrid solve into run.json (A-020; diagnostics,
//              off in timed runs: results.mg_k_<kernel>_s on rank 0 and mg_k_<kernel>_max_s over ranks, mg_solve_s;
//              A-023: per level l, mg_g<l>_{cells,ranks,calls,s,mpi_s,max_s,mpi_max_s} for the ghost exchange)
//   (no alias) poisson.mg_smooth_fused true: each smoothing sweep's two colours in one pass over the level (A-030; bitwise
//              identical to false, which makes two passes; true halves the smoother's bytes out of cache)
//   (no alias) poisson.mg_fuse_min_bytes 4194304: fuse a level's sweeps only when its phi + rhs on a rank reach this many bytes
//              (A-030; hardware-dependent, about the last-level cache per rank: in cache two passes are cheaper; rule 10)
//   (no alias) poisson.mg_restrict_fused true: each fine row's residual restricted at once, no fine residual array (A-031;
//              bitwise identical to false: residual pass, then restriction pass)
//   (no alias) poisson.mg_ghost_interp true: the coarse correction is interpolated into the fine ghosts too, so the first
//              post-smoothing sweep needs no halo exchange (A-039; bitwise identical to false, one exchange fewer per level visit)
//   (no alias) poisson.mg_ca_smooth false: 2-deep ghosts on the multigrid levels, one exchange per smoothing sweep (the first colour
//              is smoothed in the ghost ring too), the rhs ring in the first sweep's free slot, and with mg_ghost_interp both rings
//              interpolated (A-041; bitwise identical to false; 4 exchanges per V(2,1) level visit instead of 6)
//   (no alias) poisson.mg_agg_group 2: the smallest merge group per direction when a multigrid level is agglomerated onto fewer
//              ranks (A-043; 2 = the smallest divisible group; 4 = 4 x 4 groups, half the gather / scatter steps per cycle;
//              same hierarchy and arithmetic)
//   (no alias) poisson.mg_e1_fp32 true: with mg_precision mixed, mg_guess zero, mg_tol 0 and mg_max_cycles 2, the first cycle's
//              correction stays in FP32 and the FP64 phi = 0 + e1 is never formed (one full-array pass fewer per solve; A-053;
//              bitwise identical to false; other settings never use it)
//   (no alias) poisson.mg_fp64_shift 1.52587890625e-05 (2^-16): with mg_precision mixed, the first multigrid level whose x-z
//              shift 2 (cx + cz) is below this fraction of max |b_j|, and every coarser level, run in FP64 (A-054, external review
//              ITEM 3: FP32 loses the shift on the coarse levels of a large weak problem and the cycles stall or diverge). No level
//              of the scorecard meshes is below it, so their runs are unchanged. 0: off. The log's hierarchy line names the level
//   (no alias) poisson.projection_fused true: the projection in fewer passes over memory, bitwise the same results (A-032): with
//              mg the divergence goes row by row into the solver (no div array; its time then counts in poisson_solve), p += phi
//              rides on the velocity correction, and the flow-rate bulk is summed there too; false: the separate passes
//   (no alias) poisson.reductions_fused false: with mg and flow-rate forcing, each stage's bulk sum is taken from u before the
//              projection's correction (its periodic-x gradient sums to zero) and rides on the multigrid solve's last all-reduce,
//              3 all-reduces fewer per step (7 -> 4; A-042). Rounding-level change to the bulk, so it is judged by the accuracy gates
//
// Output in the output folder:
//   run.json        provenance, config, timers (docs/performance-methodology.md §7), results
//   log.txt         the log (rank 0)
//   restart.bin     u, v, w, p (raw FP64, core/fieldio.hpp) + restart.txt: line 1 time, step, dt (an adaptive run continues with that
//                   dt); then (A-056) the header: format, fields, mesh, grid hash, decomposition, precision keys, commit, the
//                   layout-free checksum and size of restart.bin. Both are written whole to .tmp, then renamed as a pair (A-061;
//                   io.restart_sync, default true: flushed to storage first). A restart refuses a different mesh or grid file, a
//                   restart.bin that is not the restart.txt's (checksum) and a missing or unreadable restart.txt (A-061), and warns
//                   on different precision keys (bool words as 1/0, A-071) or commit; a one-line restart.txt (before A-056) is
//                   read unchecked, with a warning.
//   profile.csv     statistics in the profile CSV contract (docs/validation-protocol.md §3); at the
//                   end also profile_h1.csv / profile_h2.csv, the two halves of the window (ADR-0007)
//   profiles.dat    raw per-row statistics, both walls (tools/profiles.py)
#include <mpi.h>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cerrno>
#include <cstring>
#include <fcntl.h>
#include <filesystem>
#include <map>
#include <sstream>
#include <string>
#include <system_error>
#include <unistd.h>
#include <utility>
#include "../core/comm.hpp"
#include "../core/fieldio.hpp"
#include "../core/procgrid.hpp"
#include "build_info.hpp"
#include "channel.hpp"
#include "core/env.hpp"
#include "stats.hpp"

using core::Decomp;
using core::Field;
using Env = ch395::core::Env;

namespace {
// A-022 (orch, after o017-layout-projection-v5): warn at start-up above this multigrid span ratio (PoissonMG::spanRatio)
constexpr double kMgSpanWarn = 1.10;

const std::map<std::string, std::string> kAliases = {
    {"-grid", "io.grid"},       {"-dims", "run.dims"},         {"-dt", "time.dt"},
    {"-steps", "time.steps"},   {"-les", "sgs.wale"},          {"-init", "run.init"},
    {"-noise", "run.noise"},    {"-stats", "stats.start"},     {"-every", "stats.every"},
    {"-log", "run.log_every"},  {"-save", "io.save_every"},    {"-warmup", "run.warmup_steps"},
    {"-out", "--out"}};

struct Opts {
    std::string grid, init, dims;
    int px = 0, py = 0, pz = 0;   // px: ranks across x, multigrid only (A-013; 0 = auto)
    core::NodePlacement place;     // run.node_blocks, run.node_size (A-038)
    core::GridModel gridModel;
    core::MgComputeModel mgCompute;   // A-028: run.dims auto with poisson.solver=mg
    double noise = 0.3;
    long steps = 5000, statsStart = 0, every = 10, log = 50, save = 1000, warmup = 5;
    double cfl = 0, dtMax = 1.0;   // adaptive dt (A-007): target max CFL (0 = fixed dt) and cap
    bool restartSync = true;   // A-056: io.restart_sync
    long cflEvery = 1;   // A-007: max CFL drifts 15-20 % in 10 steps; a check is ~1 % of a step (a007-cfl-every-cost)
};

std::string fmt(const char* f, double x) {
    char b[64];
    std::snprintf(b, sizeof b, f, x);
    return b;
}

// Deterministic noise in [-1, 1) from the global index: the same field on any
// number of ranks.
double noise(int gi, int gj, int gk, int comp) {
    uint64_t h = uint64_t(gi) * 0x9E3779B97F4A7C15ull ^ uint64_t(gj) * 0xC2B2AE3D27D4EB4Full ^
                 uint64_t(gk) * 0x165667B19E3779F9ull ^ uint64_t(comp + 1) * 0xD6E8FEB86659FD93ull;
    h ^= h >> 33; h *= 0xFF51AFD7ED558CCDull; h ^= h >> 33;
    return double(h >> 11) / double(1ull << 53) * 2.0 - 1.0;
}

template <class... A> std::string strf(const char* f, A... a) {   // snprintf into a string (A-056)
    char b[512];
    std::snprintf(b, sizeof b, f, a...);
    return b;
}

// A-056: the restart header (restart.txt after line 1). The same on every rank and for the same state, so a run of 20 steps and a run
// of 10 + restart + 10 write identical files (tests/restart_test.sh).
std::uint64_t gridHash(const chan::Grid& g) {   // FNV-1a over the node coordinates of the three axes, as read from the grid file
    std::uint64_t h = 0xCBF29CE484222325ull;
    for (int a = 0; a < 3; ++a)
        for (double x : g.ax[a].node) {
            unsigned char b[sizeof x];
            std::memcpy(b, &x, sizeof x);
            for (unsigned char c : b) h = (h ^ c) * 0x100000001B3ull;
        }
    return h;
}
std::string restartMesh(const chan::Grid& g) {
    return strf("%d %d %d %.17g %.17g %.17g", g.ax[0].N, g.ax[1].N, g.ax[2].N, g.ax[0].length, g.ax[1].length, g.ax[2].length);
}
std::string restartPrecision(const ch395::core::Config& cfg) {   // the keys that change the arithmetic's precision, as the run used them
    std::string s;
    for (const auto& [k, v] : cfg.used())
        // A-061 (A5): also the keys that change the rounding without a precision in their name (A-049, A-050; A-051 with FP32
        // tendencies, its own record a051-fused-rk-stage)
        if (k.find("fp32") != std::string::npos || k.find("fp64") != std::string::npos || k.find("precision") != std::string::npos ||
            k == "momentum.fused_stage" || k == "momentum.reciprocal" || k == "projection.reciprocal") {
            std::string val = v;
            if (const auto p = val.find("  (default)"); p != std::string::npos) val.erase(p);
            s += (s.empty() ? "" : " ") + k + "=" + val;
        }
    return s.empty() ? "-" : s;
}
// A-071: a key set to "true" and the same key's default (printed "1" by Config) are one setting; the restart check compares the two
// precision lines with the bool words as 1/0, so a run on the new defaults continues a v9-keyed restart without a false warning
std::string canonPrecision(const std::string& s) {
    std::istringstream is(s);
    std::string t, out;
    while (is >> t) {
        if (const auto e = t.find('='); e != std::string::npos) {
            const std::string v = t.substr(e + 1);
            if (v == "true" || v == "on" || v == "yes") t = t.substr(0, e + 1) + "1";
            else if (v == "false" || v == "off" || v == "no") t = t.substr(0, e + 1) + "0";
        }
        out += (out.empty() ? "" : " ") + t;
    }
    return out;
}
std::string restartHeader(const chan::Grid& g, const Decomp& d, const ch395::core::Config& cfg) {
    return "format ch395-restart 2\nfields u v w p\nmesh " + restartMesh(g) + "\n" + strf("grid %016llx\n", (unsigned long long)gridHash(g)) +
           strf("decomp %d %d %d\n", d.dims[0], d.dims[1], d.dims[2]) + "precision " + restartPrecision(cfg) + "\ncommit " +
           ch395::build::git + "\n";
}

// A-061 (A4): the pair is replaced as a pair. Both files are written whole to .tmp first (every write, flush, sync and close checked);
// only when both are complete does rank 0 rename them, restart.bin then restart.txt. If restart.txt.tmp cannot be written, neither is
// renamed and the previous pair stays (a warning; the run goes on). A kill between the two renames leaves a new restart.bin with the
// old restart.txt, which the restart refuses by its checksum ("not a pair"), with both .tmp names saying what happened.
void saveRestart(const std::string& dir, chan::Channel& c, const Decomp& d, const std::string& header, bool sync) {
    const std::string bin = dir + "/restart.bin", txt = dir + "/restart.txt", binTmp = bin + ".tmp", txtTmp = txt + ".tmp";
    core::writeFieldsFile(binTmp, {&c.U[0], &c.U[1], &c.U[2], &c.p}, d, sync);
    const std::uint64_t cs = core::fieldsChecksum({&c.U[0], &c.U[1], &c.U[2], &c.p}, d);
    int ok = 1;   // rank 0: restart.txt.tmp complete
    if (d.rank == 0) {
        FILE* f = std::fopen(txtTmp.c_str(), "w");
        if (!f) {
            ok = 0;
        } else {
            const int w = std::fprintf(f, "%.17g %ld %.17g\n%schecksum %016llx\nbytes %lld\n", c.time(), c.steps(), c.params().dt,
                                       header.c_str(), (unsigned long long)cs,
                                       4LL * d.gn[0] * d.gn[1] * d.gn[2] * (long long)sizeof(double));
            if (w < 0 || std::fflush(f) != 0 || std::ferror(f)) ok = 0;
            if (ok && sync && fsync(fileno(f)) != 0) ok = 0;
            if (std::fclose(f) != 0) ok = 0;
        }
        if (!ok) {
            std::fprintf(stderr, "[r0 WARN] cannot write %s (%s): checkpoint not updated, the previous restart pair stays\n",
                         txtTmp.c_str(), std::strerror(errno));
            std::error_code ec;
            std::filesystem::remove(binTmp, ec);
            std::filesystem::remove(txtTmp, ec);
        }
    }
    MPI_Bcast(&ok, 1, MPI_INT, 0, d.comm);   // also the barrier: every rank's part of restart.bin.tmp is closed
    if (!ok) return;
    int renamed = 1;
    if (d.rank == 0) {
        for (const auto& [from, to] : {std::pair{binTmp, bin}, std::pair{txtTmp, txt}}) {
            std::error_code ec;
            std::filesystem::rename(from, to, ec);
            if (ec) {
                std::fprintf(stderr, "[rank 0] rename %s -> %s: %s\n", from.c_str(), to.c_str(), ec.message().c_str());
                renamed = 0;
                break;
            }
        }
        if (renamed && sync) {   // the renames themselves reach storage
            const int fd = ::open(dir.c_str(), O_RDONLY | O_DIRECTORY);
            if (fd >= 0) {
                ::fsync(fd);
                ::close(fd);
            }
        }
    }
    MPI_Bcast(&renamed, 1, MPI_INT, 0, d.comm);
    if (!renamed) MPI_Abort(d.comm, 1);
}

// The grid file fixes the geometry and resolution, so record what it says next to the config: the
// hold-out check (bench/score.py) then sees a changed grading as a changed setting.
void recordGrid(ch395::core::Config& cfg, const chan::Grid& g) {
    const char* nn[3] = {"grid.nx", "grid.ny", "grid.nz"};
    const char* ll[3] = {"case.Lx", "case.Ly", "case.Lz"};
    for (int a = 0; a < 3; ++a) {
        cfg.record(nn[a], std::to_string(g.ax[a].N) + "  (grid file)");
        cfg.record(ll[a], fmt("%.10g", g.ax[a].length) + "  (grid file)");
    }
    const chan::Axis& y = g.ax[1];
    cfg.record("grid.y_ratio", fmt("%.6g", y.width[std::max(0, y.N / 2 - 1)] / y.width[0]) +
                                   "  (grid file: centre / wall cell height)");
}

int run(Env& env) {
    auto& cfg = env.cfg;
    auto& log = env.log;
    const int rank = env.rank;
    Opts o;
    chan::Params P;
    o.grid = cfg.get<std::string>("io.grid", "case/grid.dat");
    o.dims = cfg.get<std::string>("run.dims", "auto");
    if (o.dims == "mpi") {
        o.py = o.pz = 0;
    } else if (o.dims != "auto" && std::sscanf(o.dims.c_str(), "%d,%d", &o.py, &o.pz) != 2) {
        ch395::core::fatal(env, "run.dims: expected auto, mpi or PY,PZ (got '" + o.dims + "')");
    }
    o.px = int(cfg.get<long>("run.px", 0));
    o.place.blocks = cfg.get<bool>("run.node_blocks", true);   // A-038: on by default (bitwise neutral; lab-4 job 369)
    o.place.nodeSize = int(cfg.get<long>("run.node_size", 0));
    o.gridModel.alpha = cfg.get<double>("run.grid_alpha_s", o.gridModel.alpha);
    o.gridModel.beta = cfg.get<double>("run.grid_beta_s_per_byte", o.gridModel.beta);
    o.mgCompute.cellSeconds = cfg.get<double>("run.grid_mg_cell_s", o.mgCompute.cellSeconds);
    o.mgCompute.mgFraction = cfg.get<double>("run.grid_mg_fraction", o.mgCompute.mgFraction);
    o.mgCompute.rowCells = cfg.get<double>("run.grid_mg_row_cells", o.mgCompute.rowCells);
    P.dt = cfg.get<double>("time.dt", P.dt);
    o.cfl = cfg.get<double>("time.cfl", o.cfl);
    if (o.cfl > 0) {
        o.cflEvery = std::max(1L, cfg.get<long>("time.cfl_every", o.cflEvery));
        o.dtMax = cfg.get<double>("time.dt_max", o.dtMax);
    }
    o.steps = std::max(0L, cfg.get<long>("time.steps", o.steps));
    P.les = cfg.get<bool>("sgs.wale", true);
    P.Ck = cfg.get<double>("sgs.ck", P.Ck);
    P.Cw = cfg.get<double>("sgs.cw", P.Cw);
    P.waleSimd = cfg.get<bool>("sgs.wale_simd", P.waleSimd);   // A-034
    P.momentumReciprocal = cfg.get<bool>("momentum.reciprocal", P.momentumReciprocal);   // A-049
    P.projectionReciprocal = cfg.get<bool>("projection.reciprocal", P.projectionReciprocal);   // A-050
    P.tendencyFp32 = cfg.get<bool>("momentum.tendency_fp32", P.tendencyFp32);   // A-046
    P.fusedStage = cfg.get<bool>("momentum.fused_stage", P.fusedStage);   // A-051
    P.nu = cfg.get<double>("case.nu", P.nu);
    P.Ubar = cfg.get<double>("case.Ubulk", P.Ubar);
    {   // O-016
        const std::string ps = cfg.get<std::string>("time.pressure_stages", "all");
        const std::string pg = cfg.get<std::string>("time.pressure_guess", "previous");
        if (ps == "all") P.pressureStages = chan::PressureStages::All;
        else if (ps == "last") P.pressureStages = chan::PressureStages::Last;
        else ch395::core::fatal(env, "time.pressure_stages: expected all or last (got '" + ps + "')");
        if (pg == "previous") P.pressureGuess = chan::PressureGuess::Previous;
        else if (pg == "extrapolated") P.pressureGuess = chan::PressureGuess::Extrapolated;
        else if (pg == "zero") P.pressureGuess = chan::PressureGuess::Zero;
        else ch395::core::fatal(env, "time.pressure_guess: expected previous, extrapolated or zero (got '" + pg + "')");
    }
    P.fft.plan = cfg.get<std::string>("poisson.fftw_plan", P.fft.plan);
    P.fft.wisdom = cfg.get<std::string>("poisson.fftw_wisdom", "");
    {   // A-012
        const std::string ps = cfg.get<std::string>("poisson.solver", "fft");
        if (ps == "fft") P.poissonSolver = chan::PoissonSolver::Fft;
        else if (ps == "mg") P.poissonSolver = chan::PoissonSolver::Mg;
        else ch395::core::fatal(env, "poisson.solver: expected fft or mg (got '" + ps + "')");
        P.mg.tol = cfg.get<double>("poisson.mg_tol", P.mg.tol);
        P.mg.maxCycles = int(cfg.get<long>("poisson.mg_max_cycles", P.mg.maxCycles));
        P.mg.pre = int(cfg.get<long>("poisson.mg_pre", P.mg.pre));
        P.mg.post = int(cfg.get<long>("poisson.mg_post", P.mg.post));
        const std::string mg = cfg.get<std::string>("poisson.mg_guess", "zero");
        P.mg.warm = (mg == "previous" || mg == "scaled");
        P.mgGuessScaled = (mg == "scaled");
        if (!(P.mg.warm || mg == "zero"))
            ch395::core::fatal(env, "poisson.mg_guess: expected zero, previous or scaled (got '" + mg + "')");
        const std::string cy = cfg.get<std::string>("poisson.mg_cycle", "v");
        if (cy == "v") P.mg.gamma = 1;
        else if (cy == "w") P.mg.gamma = 2;
        else ch395::core::fatal(env, "poisson.mg_cycle: expected v or w (got '" + cy + "')");
        P.mg.aniso = cfg.get<double>("poisson.mg_aniso", P.mg.aniso);
        P.mg.maxFactor = int(cfg.get<long>("poisson.mg_max_factor", P.mg.maxFactor));
        const std::string pr = cfg.get<std::string>("poisson.mg_precision", "mixed");
        if (pr == "mixed") P.mg.mixed = true;
        else if (pr != "double") ch395::core::fatal(env, "poisson.mg_precision: expected double or mixed (got '" + pr + "')");
        P.mg.timers = cfg.get<bool>("poisson.mg_timers", false);
        P.mg.fusedSmooth = cfg.get<bool>("poisson.mg_smooth_fused", P.mg.fusedSmooth);
        P.mg.fuseMinBytes = cfg.get<double>("poisson.mg_fuse_min_bytes", P.mg.fuseMinBytes);
        P.mg.fusedRestrict = cfg.get<bool>("poisson.mg_restrict_fused", P.mg.fusedRestrict);
        P.mg.ghostInterp = cfg.get<bool>("poisson.mg_ghost_interp", P.mg.ghostInterp);   // A-039
        P.mg.caSmooth = cfg.get<bool>("poisson.mg_ca_smooth", P.mg.caSmooth);             // A-041
        {   // A-043; A-056: validated here, before the process-grid model uses it (spanRatio would divide by a group of 0)
            const long ag = cfg.get<long>("poisson.mg_agg_group", P.mg.aggGroup);
            if (ag < 2 || ag > 1L << 20)
                ch395::core::fatal(env, "poisson.mg_agg_group: expected an integer >= 2 (got " + std::to_string(ag) + ")");
            P.mg.aggGroup = int(ag);
        }
        P.mg.e1Fp32 = cfg.get<bool>("poisson.mg_e1_fp32", P.mg.e1Fp32);                     // A-053
        P.mg.fp64Shift = cfg.get<double>("poisson.mg_fp64_shift", P.mg.fp64Shift);          // A-054
    }
    P.projectionFused = cfg.get<bool>("poisson.projection_fused", P.projectionFused);   // A-032
    P.reductionsFused = cfg.get<bool>("poisson.reductions_fused", P.reductionsFused);   // A-042
    o.init = cfg.get<std::string>("run.init", "laminar");
    o.noise = cfg.get<double>("run.noise", o.noise);
    o.statsStart = cfg.get<long>("stats.start", o.steps / 2);
    o.every = std::max(1L, cfg.get<long>("stats.every", o.every));
    o.log = std::max(1L, cfg.get<long>("run.log_every", o.log));
    o.save = std::max(1L, cfg.get<long>("io.save_every", o.save));
    o.restartSync = cfg.get<bool>("io.restart_sync", o.restartSync);   // A-056
    o.warmup = std::max(0L, std::min(cfg.get<long>("run.warmup_steps", o.warmup), o.steps - 1));
    {   // A-066 (F3): values no run can use, and keys nothing reads (a typo would otherwise run silently with the default)
        auto positive = [&](const char* key, double v) {
            if (!(v > 0)) ch395::core::fatal(env, std::string(key) + ": expected a value > 0 (got " + fmt("%g", v) + ")");
        };
        positive("time.dt", P.dt);
        positive("case.nu", P.nu);
        positive("sgs.ck", P.Ck);
        if (o.cfl < 0) ch395::core::fatal(env, "time.cfl: expected >= 0 (0: fixed dt; got " + fmt("%g", o.cfl) + ")");
        if (o.cfl > 0) positive("time.dt_max", o.dtMax);
        else {   // read only with an adaptive dt
            cfg.allow("time.cfl_every");
            cfg.allow("time.dt_max");
        }
        // Metadata the hold-out command line carries (grid_policy.py; spec holdout.allowed_config_keys): accepted and never read,
        // so run.json's config omits it as it did before A-066. Refusing it broke the documented 590 hold-out run (A-063 re-gate).
        cfg.allow("case.re_tau_target");
        std::string bad;
        for (const std::string& k : cfg.unknown()) bad += (bad.empty() ? "" : ", ") + k;
        if (!bad.empty())
            ch395::core::fatal(env, "unknown config key(s): " + bad + " (the keys and defaults are listed at the top of case/main.cpp)");
    }
    const std::string out = env.out_dir;

    chan::Grid g = chan::readGrid(o.grid, MPI_COMM_WORLD);
    recordGrid(cfg, g);
    {   // process grid (A-003): resolve auto / mpi / PY,PZ, then refuse grids the Poisson solver cannot run
        const auto gn = chan::sizes(g);
        if (P.poissonSolver == chan::PoissonSolver::Mg) {   // A-013: px x 1 x pz (y whole), Nx % px == 0, Nz % pz == 0
            int px = o.px, pz = 0;
            if ((o.dims == "auto" || o.dims == "mpi") && px == 0) {   // A-015: cheapest on the alpha/beta model (core/procgrid.hpp)
                core::MgHaloPlan h;
                // V-cycles per solve: the fixed count, or to tol at about 0.12 per V(2,1) (a015-agg-tests-lab-12900k-2)
                const double cyc = P.mg.tol > 0 ? std::max(1.0, std::log(P.mg.tol) / std::log(0.12)) : double(P.mg.maxCycles);
                h.exchanges = (P.pressureStages == chan::PressureStages::All ? 3.0 : 1.0) * cyc * (2.0 * (P.mg.pre + P.mg.post) + 2.0);
                h.levels = core::PoissonMG::levelCount(gn[0], gn[2], g.ax[0].width[0], g.ax[2].width[0], P.mg);
                const auto ranked = core::rankMgGrids(env.size, gn[0], gn[1], gn[2], h, o.gridModel);
                if (ranked.empty())
                    ch395::core::fatal(env, "poisson.solver=mg: no px x 1 x pz grid with Nx % px == 0 and Nz % pz == 0 for " +
                                                std::to_string(env.size) + " ranks");
                // A-028: the least modelled compute (cells per rank x multigrid span x x-row overhead) + halo time. Agglomeration
                // puts coarse levels on fewer ranks (span; a019), and short x rows cost more per cell (a027-blockshape-lab-12900k-4).
                std::vector<double> span(ranked.size());
                for (size_t q = 0; q < ranked.size(); ++q)
                    span[q] = core::PoissonMG::spanRatio(gn[0], gn[2], g.ax[0].width[0], g.ax[2].width[0], ranked[q].px,
                                                         ranked[q].pz, P.mg);
                const size_t pick = core::pickMgGrid(ranked, span, gn[0], gn[1], gn[2], o.mgCompute);
                if (pick >= ranked.size())
                    ch395::core::fatal(env, "poisson.solver=mg: no grid with a valid multigrid hierarchy for " +
                                                std::to_string(env.size) + " ranks");
                px = ranked[pick].px;
                pz = ranked[pick].pz;
                const double comp = core::mgComputeSeconds(gn[0], gn[1], gn[2], px, pz, span[pick], o.mgCompute);
                log.info("process grid (multigrid) auto: %d x 1 x %d, modelled compute %.3g + halo %.3g ms/step, multigrid span "
                         "%.2f, x rows of %d (%zu valid grids; fewest-halo grid %d x 1 x %d, span %.2f)", px, pz, 1e3 * comp,
                         1e3 * ranked[pick].total(), span[pick], gn[0] / px, ranked.size(), ranked[0].px, ranked[0].pz, span[0]);
                env.metrics["grid_mg_compute_model_s"] = comp;
            } else {
                if (px == 0) px = 1;
                if (o.dims != "auto" && o.dims != "mpi" && o.py != 1)
                    ch395::core::fatal(env, "poisson.solver=mg needs y whole: run.dims=1,PZ (got " + o.dims + ")");
                pz = (o.dims == "auto" || o.dims == "mpi" || o.pz == 0) ? env.size / std::max(px, 1) : o.pz;
                if (px < 1 || long(px) * pz != env.size || gn[0] % px || gn[2] % pz)
                    ch395::core::fatal(env, "poisson.solver=mg: grid " + std::to_string(px) + " x 1 x " + std::to_string(pz) +
                                                " needs px x pz = ranks, Nx % px == 0 and Nz % pz == 0");
            }
            o.px = px;
            o.py = 1;
            o.pz = pz;
            // A-022: the span on every path (auto or explicit), and a warning when coarse levels run on far fewer ranks
            const double span = core::PoissonMG::spanRatio(gn[0], gn[2], g.ax[0].width[0], g.ax[2].width[0], px, pz, P.mg);
            env.metrics["mg_span_ratio"] = span;
            log.info("process grid (multigrid): %d x 1 x %d, multigrid span %.2f", px, pz, span);
            if (span > kMgSpanWarn)
                log.warn("multigrid span %.2f > %.2f on %d x 1 x %d: the hierarchy's critical-path work is %.0f %% above a "
                         "perfect spread (coarse levels on fewer ranks), so the solve scales poorly. Size the run so each rank's "
                         "x-z block coarsens >= 3 times before agglomerating (blocks of 2^a cells per side; case README)",
                         span, kMgSpanWarn, px, pz, 100.0 * (span - 1.0));
        } else {
        if (o.px > 1) ch395::core::fatal(env, "run.px > 1 needs poisson.solver=mg (the FFT solve needs whole x lines)");
        o.px = 1;
        int mpiDims[3] = {1, 0, 0};
        MPI_Dims_create(env.size, 3, mpiDims);
        const bool mpiOk = core::gridValid(gn[0], gn[1], gn[2], mpiDims[1], mpiDims[2]);
        const core::GridCost mpiCost = core::gridCost(gn[0], gn[1], gn[2], mpiDims[1], mpiDims[2], o.gridModel);
        if (o.dims == "auto") {
            const auto ranked = core::rankGrids(env.size, gn[0], gn[1], gn[2], o.gridModel);
            if (ranked.empty()) {
                char m[200];
                std::snprintf(m, sizeof m, "run.dims auto: no valid 1 x py x pz grid for %d ranks on %d x %d x %d "
                              "(need py <= min(Ny, Nz), pz <= min(Nx, Nz))", env.size, gn[0], gn[1], gn[2]);
                ch395::core::fatal(env, m);
            }
            o.py = ranked[0].py;
            o.pz = ranked[0].pz;
            log.info("process grid auto: 1 x %d x %d, model %.3g us/step (latency %.3g + bandwidth %.3g); MPI default 1 x %d "
                     "x %d: %s, %.3g us/step", o.py, o.pz, 1e6 * ranked[0].total(), 1e6 * ranked[0].latency,
                     1e6 * ranked[0].bandwidth, mpiDims[1], mpiDims[2], mpiOk ? "valid" : "INVALID", 1e6 * mpiCost.total());
            env.metrics["grid_model_s"] = ranked[0].total();
            env.metrics["grid_model_mpi_default_s"] = mpiCost.total();
        } else {
            if (o.py < 0 || o.pz < 0 || (o.py > 0 && env.size % o.py) || (o.pz > 0 && env.size % o.pz) ||
                (o.py > 0 && o.pz > 0 && o.py * o.pz != env.size))
                ch395::core::fatal(env, "run.dims " + o.dims + ": does not factor the " + std::to_string(env.size) + " ranks");
            int dims[3] = {1, o.py, o.pz};
            MPI_Dims_create(env.size, 3, dims);
            if (!core::gridValid(gn[0], gn[1], gn[2], dims[1], dims[2])) {
                char m[240];
                std::snprintf(m, sizeof m, "run.dims %s: grid 1 x %d x %d is not valid on %d x %d x %d (need py <= min(Ny, Nz), "
                              "pz <= min(Nx, Nz)); use run.dims=auto", o.dims.c_str(), dims[1], dims[2], gn[0], gn[1], gn[2]);
                ch395::core::fatal(env, m);
            }
            o.py = dims[1];
            o.pz = dims[2];
        }
        }
        env.info["process_grid_mode"] = o.dims;
    }
    Decomp d = core::makeDecomp(MPI_COMM_WORLD, chan::sizes(g), {true, false, true}, {o.px, o.py, o.pz}, o.place);
    if (d.node.measured) {   // A-038
        const core::NodeInfo& ni = d.node;
        const double fr = ni.nbrMsgs ? double(ni.offNode) / double(ni.nbrMsgs) : 0.0;
        const double f0 = ni.nbrMsgs ? double(ni.offNodeDefault) / double(ni.nbrMsgs) : 0.0;
        log.info("node placement: %d node(s) of %d ranks (%s); %s; off-node neighbour messages per exchange %ld of %ld (%.1f %%), "
                 "MPI's default order %ld (%.1f %%)",
                 ni.nodes, ni.nodeSize, o.place.nodeSize > 0 ? "virtual, run.node_size" : "shared memory",
                 ni.applied ? ("blocks " + std::to_string(ni.block[0]) + " x " + std::to_string(ni.block[1]) + " x " +
                               std::to_string(ni.block[2]) + " per node").c_str()
                            : (std::string("default order: ") + ni.why).c_str(),
                 ni.offNode, ni.nbrMsgs, 100 * fr, ni.offNodeDefault, 100 * f0);
        env.info["node_blocks"] = ni.applied ? std::to_string(ni.block[0]) + "x" + std::to_string(ni.block[1]) + "x" +
                                                   std::to_string(ni.block[2])
                                             : "off";
        env.metrics["node_size"] = ni.nodeSize;
        env.metrics["nodes"] = ni.nodes;
        env.metrics["node_offnode_msgs_per_exchange"] = double(ni.offNode);
        env.metrics["node_offnode_msgs_default"] = double(ni.offNodeDefault);
        env.metrics["node_nbr_msgs_per_exchange"] = double(ni.nbrMsgs);
    }
    chan::Channel c(d, g, P);
    if (const core::PoissonFFT* pf = c.poissonFFT()) {
        double planMax = pf->planSeconds();   // once at start-up
        MPI_Allreduce(MPI_IN_PLACE, &planMax, 1, MPI_DOUBLE, MPI_MAX, d.comm);
        log.info("FFTW plans: %s in %.3f s (max over ranks); wisdom %s: %ld bytes read, %ld written", P.fft.plan.c_str(),
                 planMax, P.fft.wisdom.empty() ? "(none)" : P.fft.wisdom.c_str(), pf->wisdomRead(), pf->wisdomWritten());
        env.metrics["fft_plan_s"] = planMax;
    } else {
        log.info("Poisson: multigrid, levels %s; %s(%d,%d) cycles to tol %g (max %d), aniso %g, %s start, %s, %s sweeps, %s restriction",
                 c.poissonMG()->describe().c_str(), P.mg.gamma == 2 ? "W" : "V", P.mg.pre, P.mg.post, P.mg.tol,
                 P.mg.maxCycles, P.mg.aniso, P.mgGuessScaled ? "scaled warm" : (P.mg.warm ? "warm" : "cold"),
                 c.poissonMG()->mixed() ? "FP32 cycles + FP64 residual (mixed)" : "FP64", P.mg.fusedSmooth ? "fused" : "two-pass",
                 P.mg.fusedRestrict ? "fused" : "two-pass");
        env.info["poisson_mg_levels"] = c.poissonMG()->describe();
        env.info["poisson_mg_precision"] = c.poissonMG()->mixed() ? "mixed" : "double";   // A-061 (A5): the solver's mode (A-054 may turn mixed off)
        env.info["poisson_mg_smooth_fused"] = P.mg.fusedSmooth ? "true" : "false";
        env.metrics["poisson_mg_fuse_min_bytes"] = P.mg.fuseMinBytes;
        env.info["poisson_mg_restrict_fused"] = P.mg.fusedRestrict ? "true" : "false";
        env.info["poisson_mg_ghost_interp"] = P.mg.ghostInterp ? "true" : "false";
        env.info["poisson_mg_ca_smooth"] = P.mg.caSmooth ? "true" : "false";
        env.info["poisson_mg_agg_group"] = std::to_string(P.mg.aggGroup);
        env.info["poisson_mg_e1_fp32"] = P.mg.e1Fp32 ? "true" : "false";
        { char b[32]; std::snprintf(b, sizeof b, "%.17g", P.mg.fp64Shift); env.info["poisson_mg_fp64_shift"] = b; }   // A-054
    }
    env.info["poisson_solver"] = P.poissonSolver == chan::PoissonSolver::Mg ? "mg" : "fft";
    env.info["poisson_projection_fused"] = P.projectionFused ? "true" : "false";
    log.info("Projection: %s passes (poisson.projection_fused)", P.projectionFused ? "fused" : "separate");
    env.info["poisson_reductions_fused"] = P.reductionsFused ? "true" : "false";
    if (P.reductionsFused && P.poissonSolver == chan::PoissonSolver::Mg && P.forcing == chan::Forcing::FlowRate)
        log.info("Reductions: the flow-rate bulk rides on the multigrid solve's all-reduce (poisson.reductions_fused, A-042)");
    env.info["sgs_wale_simd"] = P.waleSimd ? "true" : "false";
    // A-050, A-051, A-046: recorded either way since they became default (A-071, 16 Dec); the log lines stay as before
    env.info["projection_reciprocal"] = P.projectionReciprocal ? "true" : "false";
    if (P.projectionReciprocal) log.info("Projection: reciprocals instead of divisions (projection.reciprocal, A-050)");
    env.info["momentum_fused_stage"] = P.fusedStage ? "true" : "false";
    if (P.fusedStage) log.info("Momentum: rhs and RK update fused by k planes (momentum.fused_stage, A-051)");
    env.info["momentum_tendency_fp32"] = P.tendencyFp32 ? "true" : "false";
    if (P.tendencyFp32) log.info("Momentum: RK tendencies stored in FP32 (momentum.tendency_fp32, A-046)");
    env.info["momentum_reciprocal"] = P.momentumReciprocal ? "true" : "false";   // A-049: recorded either way (default on since 14 Dec)
    if (P.momentumReciprocal) {
        log.info("Momentum: reciprocals instead of divisions (momentum.reciprocal, A-049)");
    }
    if (P.les) log.info("WALE: %s (sgs.wale_simd)", P.waleSimd ? "rows, omp simd" : "scalar loop");
    const double cells = double(d.gn[0]) * d.gn[1] * d.gn[2];
    const std::string mesh = std::to_string(d.gn[0]) + "x" + std::to_string(d.gn[1]) + "x" + std::to_string(d.gn[2]);
    const std::string pgrid =
        std::to_string(d.dims[0]) + "x" + std::to_string(d.dims[1]) + "x" + std::to_string(d.dims[2]);
    const std::string dtTag = o.cfl > 0 ? "adaptive (CFL " + fmt("%g", o.cfl) + ")" : fmt("%g", P.dt);
    log.info("channel395: mesh %s, ranks %d (process grid %s), dt %s, LES %s, init %s", mesh.c_str(), d.size,
             pgrid.c_str(), dtTag.c_str(), P.les ? "WALE" : "off", o.init.c_str());
    env.info["mesh"] = mesh;
    env.info["process_grid"] = pgrid;
    env.metrics["cells"] = cells;
    env.metrics["dt"] = P.dt;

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
        c.pressureFromRestart();   // A-061 (A7)
        // readFields fills interiors only. The first substep reads p's face ghosts (pressure
        // gradient across the periodic x wrap and rank boundaries), so fill them now (A-001).
        core::exchange({&c.p}, d);
        double t = 0, dtr = 0;
        long n = 0;
        // A-056: the checksum is collective, so every rank computes it; rank 0 checks the header and aborts every rank on a mismatch
        const std::uint64_t cs = core::fieldsChecksum({&c.U[0], &c.U[1], &c.U[2], &c.p}, d);
        if (rank == 0) {
            std::string txt = file.substr(0, file.size() - 4) + ".txt";
            FILE* f = std::fopen(txt.c_str(), "r");
            const int got = f ? std::fscanf(f, "%lf %ld %lf", &t, &n, &dtr) : 0;
            if (got < 2) {   // A-061 (A4): nothing to check restart.bin against (mesh, grid, checksum), and the clock is unknown
                if (f) std::fclose(f);
                ch395::core::fatal(env, "restart " + file + ": " + txt + (f ? " is unreadable (line 1 is not 'time step dt')"
                                                                            : " is missing") +
                                            ": restart.bin cannot be checked (mesh, grid file, checksum) and the clock is unknown");
            }
            if (got < 3) dtr = 0;
            std::map<std::string, std::string> hd;   // the header lines after line 1: key -> rest of the line
            if (f) {
                char line[4096];
                if (!std::fgets(line, sizeof line, f)) line[0] = 0;   // the rest of line 1
                while (std::fgets(line, sizeof line, f)) {
                    std::string s(line);
                    while (!s.empty() && (s.back() == '\n' || s.back() == '\r')) s.pop_back();
                    const auto sp = s.find(' ');
                    if (sp != std::string::npos) hd[s.substr(0, sp)] = s.substr(sp + 1);
                }
                std::fclose(f);
            }
            if (hd.empty()) {
                if (got >= 2) log.warn("%s has no header (written before A-056): mesh and checksum not checked", txt.c_str());
            } else {
                auto refuse = [&](const std::string& why) { ch395::core::fatal(env, "restart " + file + ": " + why); };
                if (hd["format"] != "ch395-restart 2") refuse("unknown restart.txt format '" + hd["format"] + "'");
                if (hd["mesh"] != restartMesh(g))
                    refuse("written on mesh " + hd["mesh"] + ", this run's mesh is " + restartMesh(g) + " (Nx Ny Nz Lx Ly Lz)");
                if (hd["grid"] != strf("%016llx", (unsigned long long)gridHash(g)))
                    refuse("written with a different grid file (node coordinates hash " + hd["grid"] + ")");
                if (hd["checksum"] != strf("%016llx", (unsigned long long)cs))
                    refuse("restart.bin's checksum " + strf("%016llx", (unsigned long long)cs) + " is not restart.txt's " + hd["checksum"] +
                           ": the two files are not a pair (an interrupted save?) or restart.bin is damaged");
                if (canonPrecision(hd["precision"]) != canonPrecision(restartPrecision(cfg)))
                    log.warn("restart written with precision keys [%s], this run uses [%s]: not a bitwise continuation",
                             hd["precision"].c_str(), restartPrecision(cfg).c_str());
                if (hd["commit"] != ch395::build::git)
                    log.warn("restart written by %s, this build is %s", hd["commit"].c_str(), ch395::build::git);
                log.info("restart %s: header checked (mesh, grid, checksum %s); written on decomp %s", file.c_str(), hd["checksum"].c_str(),
                         hd["decomp"].c_str());
            }
        }
        MPI_Bcast(&t, 1, MPI_DOUBLE, 0, d.comm);
        MPI_Bcast(&n, 1, MPI_LONG, 0, d.comm);
        MPI_Bcast(&dtr, 1, MPI_DOUBLE, 0, d.comm);
        c.setClock(t, n);
        if (o.cfl > 0 && dtr > 0) c.setDt(dtr);   // an adaptive run continues bitwise with the saved dt
    } else {
        log.error("unknown run.init %s (laminar | foam:FILE | restart:FILE)", o.init.c_str());
        env.info["status"] = "bad init";
        return 2;
    }
    {
        c.fillGhosts();   // A-063 (C1): cfl() reads both faces of each cell
        const double b = c.bulk(), cf = c.cfl();
        double dv, dr;
        c.divNorms(dv, dr);
        log.info("initial: bulk %.6f  max|div| %.2e  rms|div| %.2e  CFL %.3f", b, dv, dr, cf);
    }

    // Statistics window (stats.start, steps], split in two halves by sample count (ADR-0007). With adaptive dt the
    // halves then differ in simulated time by ~1-2 % (A-007); each half's means are weighted by time.
    const long nSamples = o.steps > o.statsStart ? (o.steps - o.statsStart) / o.every : 0;
    const long nMid = o.statsStart + (nSamples / 2) * o.every;   // last step of the first half
    const std::string solverTag = std::string("channel395 ") + ch395::build::git + " (" + mesh + ", " +
                                  std::to_string(d.size) + " ranks, dt " + (o.cfl > 0 ? fmt("adaptive CFL %g", o.cfl) : fmt("%g", P.dt)) +
                                  (P.les ? ", WALE)" : ", no SGS)");
    chan::Stats st(d, g);

    // Timers (docs/performance-methodology.md §7). Channel keeps its own per-part sums inside step();
    // they are added to env.timers at the end. Everything is reset after the warm-up steps.
    auto& T = env.timers;
    const int tStep = T.id("step"), tMomentum = T.id("momentum"), tSgs = T.id("sgs"), tPoisson = T.id("poisson"),
              tHalo = T.id("halo"), tStats = T.id("stats"), tIo = T.id("io"), tRed = T.id("reduction"),
              tTranspose = T.id("transpose"),   // part of poisson
              tPsolve = T.id("poisson_solve");  // part of poisson: the solver alone (A-012)
    core::CommStats c0 = core::stats;
    double tLoop = 0, fLog = 0;
    long nLog = 0, done = 0;
    const bool adaptive = o.cfl > 0;
    const double tRun0 = c.time();
    double tSample = c.time(), dtLo = 1e300, dtHi = 0;
    double tLast = MPI_Wtime();
    int rc = 0;
    log.info("%8s %10s %6s %10s %11s %9s %9s %9s %9s %8s", "step", "time", "CFL", "bulk", "force", "utau_f", "utau_w",
             "max|div|", "rms|div|", "ms/step");
    for (long n = 1; n <= o.steps; ++n) {
        if (n == o.warmup + 1) {   // measured part starts here
            T.reset();
            c.timers = chan::Timers{};
            if (core::PoissonMG* mgr = c.poissonMG()) mgr->resetCounters();   // A-061 (A5): run.json's mg_* cover the same steps
            c0 = core::stats;
            tLoop = 0;
        }
        const double t0 = MPI_Wtime();
        T.start(tStep);
        if (adaptive && c.steps() % o.cflEvery == 0) {   // global step count, so a restart re-sets dt at the same steps
            c.refreshGhosts();   // A-063 (C1): cfl() reads both faces of each cell; step()'s first stage then skips its own fill
            auto s = T.scope(tRed);
            const double cf = c.cfl();                   // dt * max(Courant, diffusion number)
            if (cf > 0) c.setDt(std::min(o.dtMax, c.params().dt * o.cfl / cf));
        }
        dtLo = std::min(dtLo, c.params().dt);   // the dt this step uses
        dtHi = std::max(dtHi, c.params().dt);
        if (n == o.statsStart + 1) {
            st.begin(c.time());
            tSample = c.time();
        }
        c.step();
        ++done;
        fLog += c.force();
        ++nLog;
        if (n > o.statsStart) {
            st.addForce(c.force(), c.time(), adaptive ? c.params().dt : 1.0);
            if ((n - o.statsStart) % o.every == 0) {
                auto s = T.scope(tStats);
                st.sample(c, adaptive ? c.time() - tSample : 1.0);   // weight = the time this sample stands for
                tSample = c.time();
            }
            if (n == nMid && nSamples >= 2) st.split(c.time());
        }
        bool stop = false;
        if (n % o.log == 0 || n == o.steps) {
            T.start(tRed);
            c.fillGhosts();   // A-063 (C1): before cfl(), which reads both faces of each cell (bulk and divNorms do not mind)
            const double cf = c.cfl(), b = c.bulk();
            double dv, dr;
            c.divNorms(dv, dr);
            const double tw = c.wallShear();
            T.stop(tRed);
            const double now = MPI_Wtime();
            log.info("%8ld %10.2f %6.3f %10.7f %11.4e %9.6f %9.6f %9.2e %9.2e %8.2f", c.steps(), c.time(), cf, b,
                     fLog / nLog, std::sqrt(std::max(0.0, fLog / nLog)), std::sqrt(std::fabs(tw)), dv, dr,
                     1e3 * (now - tLast) / nLog);
            tLast = now;
            fLog = 0;
            nLog = 0;
            if (!(cf < 5.0)) {
                log.error("CFL %.3g: unstable, stopping", cf);
                stop = true;
            }
        }
        if ((n % o.save == 0 || n == o.steps) && !stop) {   // never overwrite a good restart with a blown-up field
            auto s = T.scope(tIo);
            saveRestart(out, c, d, restartHeader(g, d, cfg), o.restartSync);
            if (st.samples() > 0) st.write(out, c, solverTag, n == o.steps);
        }
        T.stop(tStep);
        tLoop += MPI_Wtime() - t0;
        if (stop) {
            rc = 3;
            break;
        }
    }

    // Results for run.json (docs/performance-methodology.md §7): time per step over the measured steps,
    // max over ranks (every step synchronises all ranks, so this is the wall time of a step).
    const long measured = std::max(1L, done - o.warmup);
    const chan::Timers& ct = c.timers;
    T.add(tMomentum, ct.rhs + ct.other, measured);
    T.add(tPoisson, ct.solve, measured);
    T.add(tTranspose, ct.transpose, measured);
    T.add(tPsolve, ct.psolve, measured);
    T.add(tHalo, ct.halo, measured);
    if (P.les) T.add(tSgs, ct.nut, measured);
    double tmax = tLoop;
    MPI_Allreduce(MPI_IN_PLACE, &tmax, 1, MPI_DOUBLE, MPI_MAX, d.comm);
    const core::CommStats& s = core::stats;
    const double ns = double(measured);
    auto& M = env.metrics;
    M["steps"] = double(done);
    M["warmup_steps"] = double(std::min(o.warmup, done));
    M["time_per_step_s"] = done > o.warmup ? tmax / ns : NAN;
    M["sim_time_end"] = c.time();
    if (adaptive && done > 0) {   // bench/ divides by dt: the mean step is the right one for cost per simulated time
        M["dt"] = (c.time() - tRun0) / double(done);
        M["dt_min"] = dtLo;
        M["dt_max"] = dtHi;
    }
    M["step_end"] = double(c.steps());
    M["halo_exchanges_per_step"] = (s.haloCalls - c0.haloCalls) / ns;
    M["halo_msgs_per_step"] = (s.haloMsgs - c0.haloMsgs) / ns;
    M["halo_bytes_per_step"] = (s.haloBytes - c0.haloBytes) / ns;
    M["alltoalls_per_step"] = (s.alltoalls - c0.alltoalls) / ns;
    M["projections_per_step"] = double(ct.projections) / ns;   // Poisson solves (O-016: 3 with all, 1 with last)
    if (const core::PoissonMG* mg = c.poissonMG()) {   // A-012 (rank 0; all ranks iterate alike)
        M["mg_cycles_per_solve"] = mg->solves() ? double(mg->cycles()) / double(mg->solves()) : 0.0;
        M["mg_solves"] = double(mg->solves());
        M["mg_capped_solves"] = double(mg->capped());
        M["mg_last_residual"] = mg->lastResidual();
        M["mg_comm_s"] = mg->commSeconds();
    }
    if (P.poissonSolver == chan::PoissonSolver::Mg && P.mg.timers) {   // A-020: every rank holds a PoissonMG; the max is collective
        const core::PoissonMG* mg = c.poissonMG();
        double kt[core::PoissonMG::kNumKernels + 1], km[core::PoissonMG::kNumKernels + 1];
        for (int k = 0; k < core::PoissonMG::kNumKernels; ++k) kt[k] = mg ? mg->kernelSeconds(k) : 0.0;
        kt[core::PoissonMG::kNumKernels] = mg ? mg->solveSeconds() : 0.0;
        MPI_Allreduce(kt, km, core::PoissonMG::kNumKernels + 1, MPI_DOUBLE, MPI_MAX, d.comm);
        for (int k = 0; k < core::PoissonMG::kNumKernels; ++k) {
            const std::string n = core::PoissonMG::kernelName(k);
            M["mg_k_" + n + "_s"] = kt[k];
            M["mg_k_" + n + "_max_s"] = km[k];
        }
        M["mg_solve_s"] = kt[core::PoissonMG::kNumKernels];
        M["mg_solve_max_s"] = km[core::PoissonMG::kNumKernels];
        // A-023: the ghost exchange per level (0 = finest): rank 0's calls, time and MPI time, and the max over ranks
        const auto gs = mg ? mg->ghostSplit() : std::vector<core::PoissonMG::LevelGhosts>{};
        int nl = int(gs.size());
        MPI_Allreduce(MPI_IN_PLACE, &nl, 1, MPI_INT, MPI_MAX, d.comm);
        std::vector<double> gl(2 * size_t(nl), 0.0), gm(2 * size_t(nl), 0.0);
        for (size_t l = 0; l < gs.size(); ++l) {
            gl[2 * l] = gs[l].seconds;
            gl[2 * l + 1] = gs[l].mpiSeconds;
        }
        MPI_Allreduce(gl.data(), gm.data(), 2 * nl, MPI_DOUBLE, MPI_MAX, d.comm);
        for (size_t l = 0; l < gs.size(); ++l) {
            const std::string p = "mg_g" + std::to_string(l) + "_";
            M[p + "cells"] = double(gs[l].nxG) * double(gs[l].nzG);
            M[p + "ranks"] = double(gs[l].px * gs[l].pz);
            M[p + "calls"] = double(gs[l].calls);
            M[p + "s"] = gs[l].seconds;
            M[p + "mpi_s"] = gs[l].mpiSeconds;
            M[p + "max_s"] = gm[2 * l];
            M[p + "mpi_max_s"] = gm[2 * l + 1];
        }
    }
    M["alltoall_bytes_per_step"] = (s.alltoallBytes - c0.alltoallBytes) / ns;
    M["allreduces_per_step"] = (s.allreduces - c0.allreduces) / ns;   // rank 0; includes logging
    M["stats_samples"] = double(st.samples());
    if (st.samples() > 0) {
        const double h = 0.5 * g.ax[1].length, ut = std::sqrt(std::max(0.0, st.meanForce() * h));
        M["u_tau_force"] = ut;
        M["re_tau_force"] = ut * h / P.nu;
        env.info["profiles"] = st.samples(0) > 0 && st.samples(1) > 0 && done == o.steps
                                   ? "profile.csv profile_h1.csv profile_h2.csv"
                                   : "profile.csv";
    }
    env.info["status"] = rc == 0 ? "ok" : "unstable";
    log.info("time per step %.3f ms over %ld measured steps (max over ranks); per step, rank 0: %.1f halo exchanges, "
             "%.1f messages, %.1f kB; %.1f all-to-alls (%.1f kB); %.1f global reductions (incl. logging)",
             1e3 * M["time_per_step_s"], done - o.warmup, M["halo_exchanges_per_step"], M["halo_msgs_per_step"],
             M["halo_bytes_per_step"] / 1e3, M["alltoalls_per_step"], M["alltoall_bytes_per_step"] / 1e3,
             M["allreduces_per_step"]);
    return rc;
}

}  // namespace

int main(int argc, char** argv) {
    Env env;
    env.mode = "channel395";
    env.threaded = false;   // A-066 (F4): no threaded code in the solver (omp simd hints only, -fopenmp-simd)
    env.out_dir = "run";
    env.init(argc, argv, kAliases);
    int rc = 1;
    try {   // A-056: an exception on any rank (a malformed config value, an I/O error) aborts every rank with its message
        rc = run(env);
    } catch (const std::exception& e) {
        ch395::core::fatal(env, e.what());
    }
    env.finalize();
    return rc;
}
