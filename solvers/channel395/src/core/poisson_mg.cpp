#include "poisson_mg.hpp"
#include <algorithm>
#include <cmath>
#include <complex>
#include <cstdio>
#include <exception>
#include <initializer_list>
#include <stdexcept>
#include <type_traits>
#include "comm.hpp"

namespace core {

static void fail(const Decomp& d, const char* msg) {
    if (d.rank == 0) std::fprintf(stderr, "PoissonMG: %s\n", msg);
    MPI_Abort(d.comm, 1);
}

static int smallestFactor(int n, int maxFactor) {   // the coarsening factor for a count n (1: cannot coarsen)
    if (n <= 1) return 1;
    for (int f : {2, 3, 5, 7})
        if (f <= maxFactor && n % f == 0) return f;
    return 1;
}

// The coarsening factors from a level with global counts NxG x NzG and spacings hx, hz (the 1-rank rule, A-015): each count's
// smallest factor up to maxFactor (up to 7 while more than 64 x-z cells would otherwise stay), kept only while that direction's
// spacing is within aniso x the smallest coarsenable spacing (semi-coarsening for the x-z anisotropy). (1, 1): the coarsest level.
static void nextFactors(int NxG, int NzG, double hx, double hz, const MgOptions& o, int& fx, int& fz) {
    fx = smallestFactor(NxG, o.maxFactor);
    fz = smallestFactor(NzG, o.maxFactor);
    if (fx == 1 && fz == 1 && long(NxG) * NzG > 64) {   // still large: accept a bigger factor rather than stop
        fx = smallestFactor(NxG, 7);
        fz = smallestFactor(NzG, 7);
    }
    if (fx == 1 && fz == 1) return;
    double hmin = 1e300;
    if (fx > 1) hmin = std::min(hmin, hx);
    if (fz > 1) hmin = std::min(hmin, hz);
    fx = (fx > 1 && hx < o.aniso * hmin * (1 + 1e-12)) ? fx : 1;
    fz = (fz > 1 && hz < o.aniso * hmin * (1 + 1e-12)) ? fz : 1;
}

int PoissonMG::levelCount(int Nx, int Nz, double dx, double dz, const MgOptions& o) {
    int n = 1;
    for (;;) {
        int fx = 1, fz = 1;
        nextFactors(Nx, Nz, dx, dz, o, fx, fz);
        if (fx == 1 && fz == 1) return n;
        Nx /= fx;
        Nz /= fz;
        dx *= fx;
        dz *= fz;
        ++n;
    }
}

// Ranks to merge across a direction with p ranks and n cells per rank so that the merged block n g divides by f: the smallest
// divisor g >= gmin (MgOptions::aggGroup, at least 2) of p that does it (g = p always does, since n p, the global count, divides by f).
static int groupSize(int p, int n, int f, int gmin) {
    for (int g = gmin; g < p; ++g)
        if (p % g == 0 && (long(n) * g) % f == 0) return g;
    return p;
}

double PoissonMG::spanRatio(int Nx, int Nz, double dx, double dz, int px, int pz, const MgOptions& o) {
    if (px < 1 || pz < 1 || Nx % px != 0 || Nz % pz != 0 || o.aggGroup < 2) return 0.0;   // A-056: invalid (groupSize needs >= 2)
    const double p = double(px) * pz;
    int nx = Nx / px, nz = Nz / pz;   // this level's block per rank holding it
    double span = 0, ideal = 0;
    for (;;) {   // the constructor's hierarchy: an agglomeration and the coarsening after it are one step here
        const double cells = double(Nx) * Nz;
        span += cells / (double(px) * pz);
        ideal += cells / p;
        int fx = 1, fz = 1;
        nextFactors(Nx, Nz, dx, dz, o, fx, fz);
        if (fx == 1 && fz == 1) break;
        const int gx = nx % fx ? groupSize(px, nx, fx, o.aggGroup) : 1;
        const int gz = nz % fz ? groupSize(pz, nz, fz, o.aggGroup) : 1;
        px /= gx;
        pz /= gz;
        nx = nx * gx / fx;
        nz = nz * gz / fz;
        Nx /= fx;
        Nz /= fz;
        dx *= fx;
        dz *= fz;
    }
    return span / ideal;
}

template <class T>
static MPI_Datatype mpiType() {
    return std::is_same<T, float>::value ? MPI_FLOAT : MPI_DOUBLE;
}

PoissonMG::PoissonMG(const Decomp& d, double dx, double dz, std::vector<double> a, std::vector<double> b,
                     std::vector<double> c, const MgOptions& o)
    : d_(d), a_(std::move(a)), b_(std::move(b)), c_(std::move(c)), o_(o) {
    Ny_ = d.gn[1];
    px_ = d.dims[0];
    pz_ = d.dims[2];
    if (d.dims[1] != 1) fail(d, "needs y whole on every rank: a px x 1 x pz process grid");
    if (d.gn[0] % px_ != 0) fail(d, "needs Nx divisible by the number of ranks across x");
    if (d.gn[2] % pz_ != 0) fail(d, "needs Nz divisible by the number of ranks across z");
    if (int(a_.size()) != Ny_ || int(b_.size()) != Ny_ || int(c_.size()) != Ny_) fail(d, "a, b, c must have Ny entries");
    if (o_.maxCycles < 1 || o_.pre < 0 || o_.post < 0 || o_.pre + o_.post < 1 || !(o_.tol >= 0) || !(o_.aniso >= 1) ||
        o_.gamma < 1 || o_.gamma > 2 || o_.maxFactor < 2 || o_.aggGroup < 2 || !(o_.fp64Shift >= 0))
        fail(d, "bad options (need mg_max_cycles >= 1, mg_pre + mg_post >= 1, mg_tol >= 0, mg_aniso >= 1, mg_gamma 1 or 2, "
                "mg_max_factor >= 2, mg_agg_group >= 2, mg_fp64_shift >= 0)");

    // The hierarchy, from the GLOBAL counts (the 1-rank rule, so it is the same on every layout): coarsen x and/or z by their
    // smallest factor while a direction's spacing is within aniso x the smallest coarsenable spacing (semi-coarsening for the
    // x-z anisotropy); y is never coarsened (the smoother solves y lines exactly). A rank's block that does not divide by the
    // factor is first agglomerated onto fewer ranks (A-015).
    double hx = dx, hz = dz;
    Level<double> L0;
    L0.nx = d.n[0];
    L0.nz = d.n[2];
    L0.NxG = d.gn[0];
    L0.NzG = d.gn[2];
    L0.ioff = d.off[0];
    L0.koff = d.off[2];
    L0.px = px_;
    L0.pz = pz_;
    L0.comm = d.comm;
    L0.nbr[0][0] = d.nbr[0][0];
    L0.nbr[0][1] = d.nbr[0][1];
    L0.nbr[1][0] = d.nbr[2][0];
    L0.nbr[1][1] = d.nbr[2][1];
    lv_.push_back(L0);
    std::vector<double> hxs{hx}, hzs{hz};
    for (;;) {
        Level<double>& L = lv_.back();
        if (!L.active) break;   // the coarser levels live on other ranks
        int fx = 1, fz = 1;
        nextFactors(L.NxG, L.NzG, hx, hz, o_, fx, fz);
        if (fx == 1 && fz == 1) break;
        const int gx = L.nx % fx ? groupSize(L.px, L.nx, fx, o_.aggGroup) : 1;
        const int gz = L.nz % fz ? groupSize(L.pz, L.nz, fz, o_.aggGroup) : 1;
        if (gx > 1 || gz > 1) {   // same grid, merged onto fewer ranks; then coarsen it on the next pass
            Level<double> A = agglomerate(L, gx, gz);
            hxs.push_back(hx);
            hzs.push_back(hz);
            lv_.push_back(std::move(A));
            continue;
        }
        L.fx = fx;
        L.fz = fz;
        Level<double> C;
        C.nx = L.nx / fx;
        C.nz = L.nz / fz;
        C.NxG = L.NxG / fx;
        C.NzG = L.NzG / fz;
        C.ioff = L.ioff / fx;
        C.koff = L.koff / fz;
        C.px = L.px;
        C.pz = L.pz;
        C.comm = L.comm;
        for (int a2 = 0; a2 < 2; ++a2)
            for (int s2 = 0; s2 < 2; ++s2) C.nbr[a2][s2] = L.nbr[a2][s2];
        hx *= fx;
        hz *= fz;
        hxs.push_back(hx);
        hzs.push_back(hz);
        lv_.push_back(std::move(C));
    }
    size_t maxFace = 0;
    for (size_t l = 0; l < lv_.size(); ++l) {
        Level<double>& L = lv_[l];
        L.cx = L.NxG > 1 ? 1.0 / (hxs[l] * hxs[l]) : 0.0;
        L.cz = L.NzG > 1 ? 1.0 / (hzs[l] * hzs[l]) : 0.0;
        L.G = o_.caSmooth ? 2 : 1;   // A-041
        if (!L.active) continue;
        L.sx = L.nx + 2 * L.G;
        L.sp = L.sx * Ny_;
        maxFace = std::max(maxFace, size_t(L.G) * size_t(Ny_) * size_t(L.nz));
        const size_t n = size_t(L.sp) * size_t(L.nz + 2 * L.G);
        L.phi.assign(n, 0.0);
        L.rhs.assign(n, 0.0);
        L.res.assign(n, 0.0);
        // Thomas factors of the line operator a[j] phi[j-1] + (b[j] - 2cx - 2cz) phi[j] + c[j] phi[j+1] (non-singular when
        // cx + cz > 0; the coarsest level, which may be singular, is solved by coarseSolve instead).
        L.inv.assign(size_t(Ny_), 0.0);
        L.cp.assign(size_t(Ny_), 0.0);
        if (l + 1 < lv_.size()) {
            const double shift = -2.0 * (L.cx + L.cz);
            double cpPrev = 0;
            for (int j = 0; j < Ny_; ++j) {
                const double m = b_[size_t(j)] + shift - (j > 0 ? a_[size_t(j)] * cpPrev : 0.0);
                L.inv[size_t(j)] = 1.0 / m;
                L.cp[size_t(j)] = c_[size_t(j)] / m;
                cpPrev = L.cp[size_t(j)];
            }
        }
    }
    xs_.assign(2 * maxFace, 0.0);
    xr_.assign(2 * maxFace, 0.0);
    // A-054: the first level whose x-z shift FP32 cannot carry (MgOptions::fp64Shift). cx, cz and b_ are global, so every rank
    // holding a level decides it alike (the halo messages of a level have one type on all its ranks); a rank whose chain ends
    // early (agglomerated away) never visits the levels it does not test. The coarsest level is solved in FP64 anyway.
    if (o_.mixed && o_.fp64Shift > 0) {
        double bmax = 0;
        for (double v : b_) bmax = std::max(bmax, std::fabs(v));
        for (size_t l = 0; l + 1 < lv_.size(); ++l)
            if (2.0 * (lv_[l].cx + lv_[l].cz) < o_.fp64Shift * bmax) {
                fp64From_ = int(l);
                break;
            }
        if (fp64From_ == 0) o_.mixed = false;   // no FP32 level left: the FP64 solve
    }
    if (o_.mixed) {   // the FP32 hierarchy for the correction; the FP64 levels keep only the finest solution and rhs
        xsf_.assign(2 * maxFace, 0.0f);
        xrf_.assign(2 * maxFace, 0.0f);
        auto f32 = [](const std::vector<double>& v) { return std::vector<float>(v.begin(), v.end()); };
        lf_.resize(lv_.size());
        for (size_t l = 0; l < lv_.size(); ++l) {
            Level<double>& D = lv_[l];
            Level<float>& F = lf_[l];
            static_cast<Geom&>(F) = static_cast<const Geom&>(D);
            F.phi = f32(D.phi);
            F.rhs = f32(D.rhs);
            F.res = f32(D.res);
            F.inv = f32(D.inv);
            F.cp = f32(D.cp);
            F.tbuf = f32(D.tbuf);
            if (fp64From_ > 0 && int(l) >= fp64From_) continue;   // A-054: the FP64 levels keep their arrays
            std::vector<double>().swap(D.res);
            std::vector<double>().swap(D.inv);
            std::vector<double>().swap(D.cp);
            std::vector<double>().swap(D.tbuf);
            if (l > 0) {
                std::vector<double>().swap(D.phi);
                std::vector<double>().swap(D.rhs);
            }
        }
        if (e1Path()) e1_.assign(lf_[0].phi.size(), 0.0f);   // A-053
    }
    // Coarsest grid: gathered on every rank holding it and solved by Fourier in x, z + a tridiagonal solve in y per mode pair.
    const Geom& C = lv_.back();
    if (!C.active) return;   // the coarsest level lives on other ranks
    if (long(C.NxG) * C.NzG > 4096)
        fail(d, "coarsest grid too large (x or z has a large prime factor; raise mg_max_factor)");
    Nxc_ = C.NxG;
    Nzc_ = C.NzG;
    const int nC = C.px * C.pz;
    gath_.assign(size_t(Nxc_) * Ny_ * Nzc_, 0.0);
    blocks_.assign(size_t(nC) * size_t(C.nx) * Ny_ * size_t(C.nz), 0.0);
    cio_.resize(size_t(nC));
    cko_.resize(size_t(nC));
    for (int r = 0; r < nC; ++r) {   // every block of the coarsest level, at its global offset (all blocks have the same size)
        int co[3];
        MPI_Cart_coords(C.comm, r, 3, co);
        cio_[size_t(r)] = co[0] * C.nx;
        cko_[size_t(r)] = co[2] * C.nz;
    }
    cosx_.resize(size_t(Nxc_) * Nxc_);
    sinx_.resize(size_t(Nxc_) * Nxc_);
    cosz_.resize(size_t(Nzc_) * Nzc_);
    sinz_.resize(size_t(Nzc_) * Nzc_);
    for (int m = 0; m < Nxc_; ++m)
        for (int i = 0; i < Nxc_; ++i) {
            const double t = 2.0 * M_PI * double((long(m) * i) % Nxc_) / Nxc_;
            cosx_[size_t(m) * Nxc_ + i] = std::cos(t);
            sinx_[size_t(m) * Nxc_ + i] = std::sin(t);
        }
    for (int m = 0; m < Nzc_; ++m)
        for (int k = 0; k < Nzc_; ++k) {
            const double t = 2.0 * M_PI * double((long(m) * k) % Nzc_) / Nzc_;
            cosz_[size_t(m) * Nzc_ + k] = std::cos(t);
            sinz_[size_t(m) * Nzc_ + k] = std::sin(t);
        }
    lam_.resize(size_t(Nxc_) * Nzc_);
    for (int mz = 0; mz < Nzc_; ++mz)
        for (int mx = 0; mx < Nxc_; ++mx) {
            const double sx = std::sin(M_PI * mx / Nxc_), sz = std::sin(M_PI * mz / Nzc_);
            lam_[size_t(mx) + size_t(Nxc_) * mz] = -4.0 * (C.cx * sx * sx + C.cz * sz * sz);
        }
    cA_.resize(size_t(Nxc_) * Ny_ * Nzc_);
    cB_.resize(size_t(Nxc_) * Ny_ * Nzc_);
    cpc_.resize(size_t(Ny_));
}

PoissonMG::~PoissonMG() {
    // A-061 (A3), as Decomp (A-056): MPI_Comm_free is collective, so not while an exception unwinds on this rank only (main's
    // handler aborts every rank instead), and not after MPI_Finalize.
    int fin = 0;
    MPI_Finalized(&fin);
    if (fin || std::uncaught_exceptions() > 0) return;
    for (MPI_Comm& c : owned_)
        if (c != MPI_COMM_NULL) MPI_Comm_free(&c);
}

// The levels as rank 0 sees them (rank 0 holds every level): "60x76x90 > 60x76x45 > [3x1x2 -> 1x1x1 ranks] > 30x76x15 ...".
void PoissonMG::resetCounters() {   // A-061 (A5)
    solves_ = cycles_ = capped_ = ghostSkips_ = 0;
    commSeconds_ = solveSeconds_ = 0;
    kt_.fill(0.0);
    for (auto& L : lv_) {
        L.ghostCalls = 0;
        L.ghostS = L.ghostMpiS = 0;
    }
    for (auto& L : lf_) {
        L.ghostCalls = 0;
        L.ghostS = L.ghostMpiS = 0;
    }
}

std::vector<PoissonMG::LevelGhosts> PoissonMG::ghostSplit() const {
    std::vector<LevelGhosts> out(lv_.size());
    for (size_t l = 0; l < lv_.size(); ++l) {
        const Geom& G = lv_[l];
        LevelGhosts& g = out[l];
        g.nxG = G.NxG;
        g.nzG = G.NzG;
        g.px = G.px;
        g.pz = G.pz;
        g.active = G.active;
        g.calls = G.ghostCalls;
        g.seconds = G.ghostS;
        g.mpiSeconds = G.ghostMpiS;
        if (l < lf_.size()) {   // mixed: the FP32 hierarchy's exchanges on the same level
            g.calls += lf_[l].ghostCalls;
            g.seconds += lf_[l].ghostS;
            g.mpiSeconds += lf_[l].ghostMpiS;
        }
    }
    return out;
}

const char* PoissonMG::kernelName(int k) {
    static const char* const n[kNumKernels] = {"ghosts", "smooth", "residual", "restrict", "prolong", "coarse", "other"};
    return k >= 0 && k < kNumKernels ? n[k] : "?";
}

double PoissonMG::innerSeconds() const {
    double s = 0;
    for (int k = 0; k < kOther; ++k) s += kt_[size_t(k)];
    return s;
}

std::string PoissonMG::describe() const {
    std::string s;
    for (size_t l = 0; l < lv_.size(); ++l) {
        char b[96];
        if (lv_[l].agg)
            std::snprintf(b, sizeof b, " > [%dx1x%d -> %dx1x%d ranks]", lv_[l].px * lv_[l].gx, lv_[l].pz * lv_[l].gz, lv_[l].px,
                          lv_[l].pz);
        else
            std::snprintf(b, sizeof b, "%s%dx%dx%d", l ? " > " : "", lv_[l].NxG, Ny_, lv_[l].NzG);
        s += b;
    }
    if (fp64From_ == 0) s += " (FP64: level 0 below mg_fp64_shift, mixed off)";   // A-054
    else if (fp64From_ > 0) s += " (FP64 from level " + std::to_string(fp64From_) + ", mg_fp64_shift)";
    return s;
}

// Agglomeration of level L (held on this rank): the same global grid, with the blocks of each group of gx x gz neighbouring
// ranks merged on the group's leader (its lowest x and z coordinates). Called by every rank holding L. The leaders get a
// Cartesian communicator of their own, with the rank order of their block coordinates; every rank gets its merge group.
PoissonMG::Level<double> PoissonMG::agglomerate(const Level<double>& L, int gx, int gz) {
    Level<double> A;
    A.agg = true;
    A.gx = gx;
    A.gz = gz;
    A.NxG = L.NxG;
    A.NzG = L.NzG;
    A.px = L.px / gx;
    A.pz = L.pz / gz;
    A.mnx = L.nx;
    A.mnz = L.nz;
    A.nx = L.nx * gx;
    A.nz = L.nz * gz;
    int r, co[3];
    MPI_Comm_rank(L.comm, &r);
    MPI_Cart_coords(L.comm, r, 3, co);
    const int bx = co[0] / gx, bz = co[2] / gz, mx = co[0] % gx, mz = co[2] % gz;
    A.ioff = bx * A.nx;
    A.koff = bz * A.nz;
    A.active = mx == 0 && mz == 0;
    MPI_Comm_split(L.comm, bx * A.pz + bz, mx * gz + mz, &A.group);   // member q = mx gz + mz; the leader is 0
    owned_.push_back(A.group);
    MPI_Comm lead = MPI_COMM_NULL;
    MPI_Comm_split(L.comm, A.active ? 0 : MPI_UNDEFINED, bx * A.pz + bz, &lead);
    const size_t blk = size_t(L.nx) * Ny_ * size_t(L.nz);
    if (A.active) {
        int dims[3] = {A.px, 1, A.pz}, per[3] = {1, 0, 1};
        MPI_Cart_create(lead, 3, dims, per, 0, &A.comm);   // no reordering: rank = bx pz + bz, as split ordered them
        MPI_Comm_free(&lead);
        owned_.push_back(A.comm);
        MPI_Cart_shift(A.comm, 0, 1, &A.nbr[0][0], &A.nbr[0][1]);
        MPI_Cart_shift(A.comm, 2, 1, &A.nbr[1][0], &A.nbr[1][1]);
        A.tbuf.assign(size_t(gx) * size_t(gz) * blk, 0.0);
    } else {
        A.tbuf.assign(blk, 0.0);
    }
    return A;
}

// Ghosts of f on level L, among the ranks holding L: x first (periodic local copy with one rank across x, else one packed face
// per side), then whole z planes (x ghosts included, so corners are right).
// A-023: one exchange with both neighbours along an axis at once (two receives, two sends, one wait) instead of two blocking
// MPI_Sendrecv rounds: sendHi goes to the high neighbour and lands in its recvLo (tag tLo), sendLo to the low one (tag tHi).
// The two neighbours may be the same rank (2 ranks along the axis): the tags tell the messages apart.
template <class T>
static void exchange2(const T* sendHi, T* recvLo, const T* sendLo, T* recvHi, long n, int lo, int hi, int tLo, int tHi,
                      MPI_Comm comm) {
    MPI_Request q[4];
    MPI_Irecv(recvLo, int(n), mpiType<T>(), lo, tLo, comm, &q[0]);
    MPI_Irecv(recvHi, int(n), mpiType<T>(), hi, tHi, comm, &q[1]);
    MPI_Isend(sendHi, int(n), mpiType<T>(), hi, tLo, comm, &q[2]);
    MPI_Isend(sendLo, int(n), mpiType<T>(), lo, tHi, comm, &q[3]);
    MPI_Waitall(4, q, MPI_STATUSES_IGNORE);
}

template <class T>
T* PoissonMG::faceBuf(bool recv) {
    if constexpr (std::is_same<T, float>::value)
        return recv ? xrf_.data() : xsf_.data();
    else
        return recv ? xr_.data() : xs_.data();
}

template <class T>
void PoissonMG::ghosts(Level<T>& L, std::vector<T>& f, int depth) {
    const double tk = tic();
    const int nx = L.nx, D = depth;   // D <= L.G ghost cells on each side; D <= nx and D <= nz (A-041)
    bool comm = false;
    double t0 = 0, mpiS = 0;
    if (L.px == 1) {
        for (int k = 0; k < L.nz; ++k)
            for (int j = 0; j < Ny_; ++j) {
                T* r = f.data() + L.at(0, j, k);
                for (int g = 1; g <= D; ++g) {
                    r[-g] = r[nx - g];
                    r[nx - 1 + g] = r[g - 1];
                }
            }
    } else {
        const long m = long(D) * Ny_ * L.nz;   // values per x face
        T *sLo = faceBuf<T>(false), *sHi = sLo + m, *rLo = faceBuf<T>(true), *rHi = rLo + m;
        long q = 0;
        for (int k = 0; k < L.nz; ++k)
            for (int j = 0; j < Ny_; ++j, q += D) {
                const T* r = f.data() + L.at(0, j, k);
                for (int g = 0; g < D; ++g) {
                    sLo[q + g] = r[g];
                    sHi[q + g] = r[nx - D + g];
                }
            }
        t0 = MPI_Wtime();
        exchange2(sHi, rLo, sLo, rHi, m, L.nbr[0][0], L.nbr[0][1], 23, 24, L.comm);   // A-023: both sides at once
        const double dt = MPI_Wtime() - t0;
        commSeconds_ += dt;
        mpiS += dt;
        q = 0;
        for (int k = 0; k < L.nz; ++k)
            for (int j = 0; j < Ny_; ++j, q += D) {
                T* r = f.data() + L.at(0, j, k);
                for (int g = 0; g < D; ++g) {
                    r[-D + g] = rLo[q + g];
                    r[nx + g] = rHi[q + g];
                }
            }
        comm = true;
        stats.haloMsgs += 2;
        stats.haloBytes += 2 * m * long(sizeof(T));
    }
    const int G = L.G;   // whole planes, all G x ghost columns included (corners)
    T* lowGhost = f.data() + L.at(-G, 0, -D);
    T* first = f.data() + L.at(-G, 0, 0);
    T* lastP = f.data() + L.at(-G, 0, L.nz - D);
    T* highGhost = f.data() + L.at(-G, 0, L.nz);
    const long np = long(D) * L.sp;
    if (L.pz == 1) {
        std::copy(lastP, lastP + np, lowGhost);
        std::copy(first, first + np, highGhost);
    } else {
        t0 = MPI_Wtime();
        exchange2(lastP, lowGhost, first, highGhost, np, L.nbr[1][0], L.nbr[1][1], 21, 22, L.comm);
        const double dt = MPI_Wtime() - t0;
        commSeconds_ += dt;
        mpiS += dt;
        comm = true;
        stats.haloMsgs += 2;
        stats.haloBytes += 2 * np * long(sizeof(T));
    }
    if (comm) stats.haloCalls++;
    L.ghostCalls++;
    if (o_.timers) {   // one clock read for the kernel and the level, so the per-level split sums to kGhosts exactly
        const double el = MPI_Wtime() - tk;
        kt_[size_t(kGhosts)] += el;
        L.ghostS += el;
        L.ghostMpiS += mpiS;
    }
}

// One colour of y-line Gauss-Seidel: every line (i, k) with (global i + global k) % 2 == colour is solved exactly in y with its
// x and z neighbours (all of the other colour, or ghosts copied before the sweep) on the right-hand side.
template <class T>
void PoissonMG::smooth(Level<T>& L, int colour, bool ghostsKnown) {
    if (!ghostsKnown) ghosts(L, L.phi);
    const double tk = tic();
    for (int k = 0; k < L.nz; ++k) smoothLines(L, colour, k, 0, L.nx);
    toc(kSmooth, tk);
}

// The y lines of one colour in plane k with ilo <= i < ihi: each is one tridiagonal solve in y (forward elimination with the
// precomputed Thomas factors, then back substitution), its x and z neighbours on the right-hand side. smooth() and smoothPair()
// share this code, so a line's arithmetic is the same in both (A-030: bitwise identical).
template <class T>
void PoissonMG::smoothLines(Level<T>& L, int colour, int k, int ilo, int ihi) {
    const int i0 = ilo + (((colour + L.ioff + L.koff + k) ^ ilo) & 1);   // the first i >= ilo of this colour
    if (i0 >= ihi) return;
    const long sx = L.sx, sp = L.sp;
    const T cx = T(L.cx), cz = T(L.cz);
    const double* a = a_.data();
    const T* inv = L.inv.data();
    const T* cp = L.cp.data();
    T* P = L.phi.data() + L.at(0, 0, k);
    const T* R = L.rhs.data() + L.at(0, 0, k);
    for (int i = i0; i < ihi; i += 2)
        P[i] = (R[i] - cx * (P[i - 1] + P[i + 1]) - cz * (P[i - sp] + P[i + sp])) * inv[0];
    for (int j = 1; j < Ny_; ++j) {
        T* Pj = P + sx * j;
        const T* Rj = R + sx * j;
        const T aj = T(a[j]), ij = inv[j];
        for (int i = i0; i < ihi; i += 2)
            Pj[i] = (Rj[i] - cx * (Pj[i - 1] + Pj[i + 1]) - cz * (Pj[i - sp] + Pj[i + sp]) - aj * Pj[i - sx]) * ij;
    }
    for (int j = Ny_ - 2; j >= 0; --j) {
        T* Pj = P + sx * j;
        const T cj = cp[j];
        for (int i = i0; i < ihi; i += 2) Pj[i] -= cj * Pj[i + sx];
    }
}

// A-030: one sweep, colour c then colour 1 - c, in one pass over the level instead of two (half the smoother's bytes out of
// cache). For each plane k: colour c's lines of plane k, then colour 1 - c's lines of plane k - 1 that read no ghost
// (1 <= i <= nx - 2, 1 <= k - 1 <= nz - 2). Then the ghost exchange that smooth(1 - c) does first, and the remaining
// colour 1 - c lines (i = 0, i = nx - 1, planes 0 and nz - 1), which read ghosts. Identical to smooth(c); smooth(1 - c):
//   - a line of colour 1 - c reads only colour-c values (its x and z neighbours), all final when it runs;
//   - colour c at plane k reads colour 1 - c at planes k - 1 and k + 1 before either is updated (plane k - 1 is done after
//     plane k's colour c);
//   - the exchange sends the boundary cells (i = 0, nx - 1; planes 0, nz - 1) and plane ghosts, whose colour 1 - c values are
//     all still deferred: the same values as before smooth(1 - c);
//   - lines of one colour are independent, so their order does not matter; each line's arithmetic is smoothLines().
// The same exchanges as the two calls, in the same places. Only on levels whose phi + rhs on this rank reach
// MgOptions::fuseMinBytes: in cache the second pass is cheap, and the deferred lines (single lines across i) cost more than it
// saves (A-030: stock np 4, 0.8 MB per rank, solve +3 %; x16 np 4, 13 MB, solve -12 %).
template <class T>
void PoissonMG::smoothPair(Level<T>& L, int c, bool ghostsKnown) {
    const int nx = L.nx, nz = L.nz;
    const double bytes = double(L.phi.size() + L.rhs.size()) * double(sizeof(T));
    if (nx < 3 || nz < 3 || bytes < o_.fuseMinBytes) {   // no line reads no ghost, or the level is small: two passes
        smooth(L, c, ghostsKnown);
        smooth(L, 1 - c);
        return;
    }
    if (!ghostsKnown) ghosts(L, L.phi);
    double tk = tic();
    smoothLines(L, c, 0, 0, nx);
    for (int k = 1; k < nz; ++k) {
        smoothLines(L, c, k, 0, nx);
        if (k >= 2) smoothLines(L, 1 - c, k - 1, 1, nx - 1);
    }
    toc(kSmooth, tk);
    ghosts(L, L.phi);
    tk = tic();
    smoothLines(L, 1 - c, 0, 0, nx);
    for (int k = 1; k < nz - 1; ++k) {
        smoothLines(L, 1 - c, k, 0, 1);
        smoothLines(L, 1 - c, k, nx - 1, nx);
    }
    smoothLines(L, 1 - c, nz - 1, 0, nx);
    toc(kSmooth, tk);
}

// A-041: the same sweep (colour c, then 1 - c) with one exchange, 2 deep. Colour c is smoothed on the interior and in the first ghost
// ring (x cells -1 and nx, z planes -1 and nz, corners included): those are the neighbours' boundary lines, with the same operands
// (their colour 1 - c neighbours, still old: the second ring and the interior; the rhs ring) and the same line arithmetic
// (smoothLines), so the same values. Colour 1 - c then needs no exchange: its ghost neighbours are final. Plane by plane: colour c at
// plane k, then colour 1 - c at plane k - 1, whose colour-c neighbours (planes k - 2, k, and plane k - 1 itself) are all final, while
// colour c at plane k still reads the old colour 1 - c at planes k +- 1. Lines of one colour are independent, so this is two passes'
// result, bitwise. exch false: phi's two rings are known (zero-filled, or interpolated by prolongFrom).
template <class T>
void PoissonMG::smoothPairCA(Level<T>& L, int c, bool exch) {
    if (exch) ghosts(L, L.phi, 2);
    const double tk = tic();
    const int nx = L.nx, nz = L.nz;
    for (int k = -1; k <= nz; ++k) {
        smoothLines(L, c, k, -1, nx + 1);
        if (k >= 1) smoothLines(L, 1 - c, k - 1, 0, nx);
    }
    toc(kSmooth, tk);
}

// One row of rhs - L phi (residual() and residualRestrict() share it, so a cell's arithmetic is the same in both; A-031).
// S = float with T = double (A-053, residualE1()): phi = 0 + e1 held in FP32, each value read as T(0) + T(e1), which is the value
// the FP64 phi = 0 + e1 holds, so the row's arithmetic is that of the FP64 phi.
template <class T, class U, class S = T>
static inline void residualRow(const S* P, const T* R, U* E, int nx, long sx, long sp, T cx, T cz, T aj, T bj, T cj, bool lo,
                               bool hi) {
    auto p = [P](long q) -> T {
        if constexpr (std::is_same<S, T>::value)
            return P[q];
        else
            return T(0) + T(P[q]);
    };
    for (int i = 0; i < nx; ++i) {
        T l = cx * (p(i - 1) + p(i + 1)) + cz * (p(i - sp) + p(i + sp)) + bj * p(i);
        if (lo) l += aj * p(i - sx);
        if (hi) l += cj * p(i + sx);
        E[i] = U(R[i] - l);
    }
}

// rhs - L phi on level L, into out (L's layout; U: its precision, e.g. the FP32 correction's rhs from the FP64 level).
template <class T, class U>
void PoissonMG::residual(Level<T>& L, std::vector<U>& out, int depth) {
    ghosts(L, L.phi, depth);   // A-041: 2 deep when prolongFrom will interpolate into both rings
    const double tk = tic();
    const int nx = L.nx;
    const long sx = L.sx, sp = L.sp;
    const T cx = T(L.cx), cz = T(L.cz);
    const double diag = -2.0 * (L.cx + L.cz);
    for (int k = 0; k < L.nz; ++k)
        for (int j = 0; j < Ny_; ++j) {
            const T aj = T(a_[size_t(j)]), bj = T(b_[size_t(j)] + diag), cj = T(c_[size_t(j)]);
            residualRow(L.phi.data() + L.at(0, j, k), L.rhs.data() + L.at(0, j, k), out.data() + L.at(0, j, k), nx, sx, sp, cx,
                        cz, aj, bj, cj, j > 0, j < Ny_ - 1);
        }
    toc(kResidual, tk);
}

// A-053: residual(L, F.rhs) with L.phi = 0 + e1, from e1_ (FP32; its first ghost ring exchanged in FP32, the neighbours' e1, whose
// 0 + double() is what L.phi's exchange would bring), through residualRow, so the same rows bitwise.
void PoissonMG::residualE1(Level<double>& L, Level<float>& F) {
    ghosts(F, e1_, 1);
    const double tk = tic();
    const int nx = L.nx;
    const long sx = L.sx, sp = L.sp;
    const double cx = L.cx, cz = L.cz;
    const double diag = -2.0 * (L.cx + L.cz);
    for (int k = 0; k < L.nz; ++k)
        for (int j = 0; j < Ny_; ++j) {
            const double aj = a_[size_t(j)], bj = b_[size_t(j)] + diag, cj = c_[size_t(j)];
            residualRow(e1_.data() + L.at(0, j, k), L.rhs.data() + L.at(0, j, k), F.rhs.data() + L.at(0, j, k), nx, sx, sp, cx,
                        cz, aj, bj, cj, j > 0, j < Ny_ - 1);
        }
    toc(kResidual, tk);
}


// Row kernels of the transfers (A-021), with the coarsening factor FX a compile-time constant so that the loop along the row
// vectorises (A-020: the generic loops, with a divide and modulo by the factor per element, did not). Fine cell I FX + p of a row
// belongs to coarse cell I.
// acc[I] += the FX fine values of coarse cell I (in order p = 0 .. FX-1: the same sums as the generic loop, bitwise).
template <int FX, class T>
static inline void restrictRow(T* acc, const T* E, int cnx) {
    for (int I = 0; I < cnx; ++I) {
        T s = acc[I];
        for (int p = 0; p < FX; ++p) s += E[I * FX + p];
        acc[I] = s;
    }
}
template <class T>
static inline void restrictRowAny(T* acc, const T* E, int cnx, int fx) {
    for (int I = 0; I < cnx; ++I) {
        T s = acc[I];
        for (int p = 0; p < fx; ++p) s += E[I * fx + p];
        acc[I] = s;
    }
}
// w1 a + w2 b with one explicit rounding pattern, fma(w1, a, w2 b), in every copy of every loop (A-039). Written as a * b + c * d the
// compiler may contract it to an FMA one way in a vectorised loop and another way (or not at all) in scalar code (GCC's default for
// C++ is -ffp-contract=fast): job 358 found the interpolated ghosts 1e-12 off the neighbour's interior cells on lab-2, and a
// -ffp-contract=off build identical (job 359). std::fma leaves the compiler nothing to choose; with -march=native it is one
// instruction on every x86-64-v3 and ARMv8 core.
template <class T>
static inline T lerp2(T w1, T a, T w2, T b) {
    return std::fma(w1, a, w2 * b);
}

// P[I FX + p] += linear interpolation in x of t (a coarse row, t[-1] and t[cnx] its ghosts): fine cell p of coarse cell I sits at
// ox = (p + 1/2) / FX - 1/2 coarse cells from its centre, so it takes 1 - |ox| of t[I] and |ox| of the neighbour on that side.
template <int FX, class T>
static inline void prolongRow(T* P, const T* t, int cnx) {
    for (int I = 0; I < cnx; ++I)
        for (int p = 0; p < FX; ++p) {
            const double ox = (p + 0.5) / FX - 0.5;
            const T w2 = T(std::fabs(ox)), w1 = T(1.0 - std::fabs(ox));
            P[I * FX + p] += lerp2(w1, t[I], w2, t[ox < 0 ? I - 1 : I + 1]);
        }
}
template <class T>
static inline void prolongRowAny(T* P, const T* t, int cnx, int fx) {
    for (int I = 0; I < cnx; ++I)
        for (int p = 0; p < fx; ++p) {
            const double ox = (p + 0.5) / fx - 0.5;
            const T w2 = T(std::fabs(ox)), w1 = T(1.0 - std::fabs(ox));
            P[I * fx + p] += lerp2(w1, t[I], w2, t[ox < 0 ? I - 1 : I + 1]);
        }
}

// Level l's residual -> level l+1's rhs (cell averages); level l+1's phi = 0. Into an agglomerated level: the residual blocks
// of the merge group are gathered on its leader (the same grid, no averaging).
template <class T>
void PoissonMG::restrictTo(std::vector<Level<T>>& lv, int l) {
    Level<T>& F = lv[size_t(l)];
    Level<T>& C = lv[size_t(l) + 1];
    if (C.agg) {
        const long blk = long(F.nx) * Ny_ * F.nz;
        T* tb = C.tbuf.data();   // the leader's own block goes in slot 0 (MPI_IN_PLACE)
        for (int k = 0; k < F.nz; ++k)
            for (int j = 0; j < Ny_; ++j) {
                const T* E = F.res.data() + F.at(0, j, k);
                std::copy(E, E + F.nx, tb + long(F.nx) * (j + long(Ny_) * k));
            }
        const double t0 = MPI_Wtime();
        if (C.active)
            MPI_Gather(MPI_IN_PLACE, int(blk), mpiType<T>(), tb, int(blk), mpiType<T>(), 0, C.group);
        else
            MPI_Gather(tb, int(blk), mpiType<T>(), nullptr, int(blk), mpiType<T>(), 0, C.group);
        commSeconds_ += MPI_Wtime() - t0;
        stats.haloMsgs += C.active ? C.gx * C.gz - 1 : 1;
        stats.haloBytes += (C.active ? 0 : blk) * long(sizeof(T));
        if (!C.active) return;
        std::fill(C.phi.begin(), C.phi.end(), T(0));
        C.phiZero = true;
        C.rhsRing = false;
        for (int q = 0; q < C.gx * C.gz; ++q) {   // member q = mx gz + mz sits at (mx mnx, mz mnz) in the merged block
            const int i0 = (q / C.gz) * C.mnx, k0 = (q % C.gz) * C.mnz;
            const T* B = tb + size_t(q) * size_t(blk);
            for (int k = 0; k < C.mnz; ++k)
                for (int j = 0; j < Ny_; ++j)
                    std::copy(B + long(C.mnx) * (j + long(Ny_) * k), B + long(C.mnx) * (j + long(Ny_) * k) + C.mnx,
                              C.rhs.data() + C.at(i0, j, k0 + k));
        }
        return;
    }
    const int fx = F.fx, fz = F.fz, cnx = C.nx;   // a coarsened (not agglomerated) level: F.nx == cnx fx
    const T w = T(1.0 / (fx * fz));
    std::fill(C.phi.begin(), C.phi.end(), T(0));
    C.phiZero = true;
    C.rhsRing = false;
    std::vector<T> acc(static_cast<size_t>(cnx));
    for (int K = 0; K < C.nz; ++K)
        for (int j = 0; j < Ny_; ++j) {
            std::fill(acc.begin(), acc.end(), T(0));
            for (int q = 0; q < fz; ++q) {
                const T* E = F.res.data() + F.at(0, j, K * fz + q);
                switch (fx) {
                    case 1: restrictRow<1>(acc.data(), E, cnx); break;
                    case 2: restrictRow<2>(acc.data(), E, cnx); break;
                    case 3: restrictRow<3>(acc.data(), E, cnx); break;
                    default: restrictRowAny(acc.data(), E, cnx, fx);
                }
            }
            T* Rc = C.rhs.data() + C.at(0, j, K);
            for (int I = 0; I < cnx; ++I) Rc[I] = w * acc[size_t(I)];
        }
}

// A-031: residual(F, F.res) then restrictTo(lv, l) into a coarsened (not agglomerated) level, without the fine residual array:
// each fine row's residual goes into a row buffer and is restricted at once, so F.res is never written or read back (out of
// cache: one write and one read of the fine level fewer per visit). The same rows in the same order through the same row
// kernels (residualRow, restrictRow): bitwise the two calls' result. The fused time is counted in kResidual.
template <class T>
void PoissonMG::residualRestrict(std::vector<Level<T>>& lv, int l, int depth) {
    Level<T>& F = lv[size_t(l)];
    Level<T>& C = lv[size_t(l) + 1];
    ghosts(F, F.phi, depth);
    const double tk = tic();
    const int nx = F.nx, fx = F.fx, fz = F.fz, cnx = C.nx;   // F.nx == cnx fx
    const long sx = F.sx, sp = F.sp;
    const T cx = T(F.cx), cz = T(F.cz);
    const double diag = -2.0 * (F.cx + F.cz);
    const T w = T(1.0 / (fx * fz));
    std::fill(C.phi.begin(), C.phi.end(), T(0));
    C.phiZero = true;
    C.rhsRing = false;
    std::vector<T> acc(static_cast<size_t>(cnx)), row(static_cast<size_t>(nx));
    for (int K = 0; K < C.nz; ++K)
        for (int j = 0; j < Ny_; ++j) {
            const T aj = T(a_[size_t(j)]), bj = T(b_[size_t(j)] + diag), cj = T(c_[size_t(j)]);
            std::fill(acc.begin(), acc.end(), T(0));
            for (int q = 0; q < fz; ++q) {
                const int k = K * fz + q;
                residualRow(F.phi.data() + F.at(0, j, k), F.rhs.data() + F.at(0, j, k), row.data(), nx, sx, sp, cx, cz, aj, bj,
                            cj, j > 0, j < Ny_ - 1);
                switch (fx) {
                    case 1: restrictRow<1>(acc.data(), row.data(), cnx); break;
                    case 2: restrictRow<2>(acc.data(), row.data(), cnx); break;
                    case 3: restrictRow<3>(acc.data(), row.data(), cnx); break;
                    default: restrictRowAny(acc.data(), row.data(), cnx, fx);
                }
            }
            T* Rc = C.rhs.data() + C.at(0, j, K);
            for (int I = 0; I < cnx; ++I) Rc[I] = w * acc[size_t(I)];
        }
    toc(kResidual, tk);
}

// Level l's phi -> added to level l-1's phi, by linear interpolation in x and z between coarse cell centres. From an
// agglomerated level: its blocks are scattered back to the merge group (the same grid, added as they are).
// One fine cell's interpolated correction by prolongRow's arithmetic (A-039: the fine ghosts; lerp2 makes it the same rounding as
// the vectorised interior's). I2 is clamped only where its weight is 0 (factor 1), so the value is the same as the interior's:
// fma(1, x, 0 * y) == fma(1, x, 0 * x) == x for finite values.
template <class T>
static inline T prolongCell(const T* t, int I, int p, int fx, int lo, int hi) {
    const double ox = (p + 0.5) / fx - 0.5;
    const T w2 = T(std::fabs(ox)), w1 = T(1.0 - std::fabs(ox));
    int I2 = ox < 0 ? I - 1 : I + 1;
    if (I2 < lo || I2 > hi) I2 = I;
    return lerp2(w1, t[I], w2, t[I2]);
}

// Level l's correction -> level l-1's phi. Returns true when it also updated level l-1's ghosts (A-039, MgOptions::ghostInterp):
// the fine ghosts were exchanged after the last pre-smoothing sweep (by the residual) and the neighbour's interior has not changed
// since; the coarse ghosts were just exchanged; so the neighbour's interpolation of its own cells, done with the same operands in the
// same order, gives the same values, and the first post-smoothing sweep needs no exchange. Ghost cells: x i = -1 (cell fx - 1 of
// coarse cell -1) and nx (cell 0 of coarse cell cnx), z planes k = -1 and nz the same way, x ghosts included (corners: the
// coarse z ghosts carry the coarse x ghosts).
template <class T>
int PoissonMG::prolongFrom(std::vector<Level<T>>& lv, int l) {
    Level<T>& F = lv[size_t(l) - 1];
    Level<T>& C = lv[size_t(l)];
    if (C.agg) {
        const long blk = long(F.nx) * Ny_ * F.nz;
        T* tb = C.tbuf.data();
        if (C.active)
            for (int q = 0; q < C.gx * C.gz; ++q) {
                const int i0 = (q / C.gz) * C.mnx, k0 = (q % C.gz) * C.mnz;
                T* B = tb + size_t(q) * size_t(blk);
                for (int k = 0; k < C.mnz; ++k)
                    for (int j = 0; j < Ny_; ++j) {
                        const T* P = C.phi.data() + C.at(i0, j, k0 + k);
                        std::copy(P, P + C.mnx, B + long(C.mnx) * (j + long(Ny_) * k));
                    }
            }
        const double t0 = MPI_Wtime();
        if (C.active)
            MPI_Scatter(tb, int(blk), mpiType<T>(), MPI_IN_PLACE, int(blk), mpiType<T>(), 0, C.group);
        else
            MPI_Scatter(nullptr, int(blk), mpiType<T>(), tb, int(blk), mpiType<T>(), 0, C.group);
        commSeconds_ += MPI_Wtime() - t0;
        stats.haloMsgs += C.active ? C.gx * C.gz - 1 : 0;
        stats.haloBytes += (C.active ? (C.gx * C.gz - 1) * blk : 0) * long(sizeof(T));
        for (int k = 0; k < F.nz; ++k)   // this rank's block: slot 0 on the leader, the received one on a member
            for (int j = 0; j < Ny_; ++j) {
                T* P = F.phi.data() + F.at(0, j, k);
                const T* B = tb + long(F.nx) * (j + long(Ny_) * k);
                for (int i = 0; i < F.nx; ++i) P[i] += B[i];
            }
        return 0;   // the agglomerated path writes the interior only
    }
    const int R = interpRings(F, C);   // fine ghost rings to interpolate too (A-039: 1; A-041: 2, from 2 coarse rings)
    ghosts(C, C.phi, R > 1 ? R : 1);
    const int fx = F.fx, fz = F.fz, cnx = C.nx;   // a coarsened (not agglomerated) level: F.nx == cnx fx
    const int cr = R > 1 ? R : 1;   // coarse ghost cells in t and in the z blend
    std::vector<T> row(static_cast<size_t>(cnx) + 2 * size_t(cr));
    T* t = row.data() + cr;   // t[-cr .. cnx + cr - 1]: the coarse row blended in z, x ghosts included
    for (int k = -R; k < F.nz + R; ++k) {
        const int K = k >= 0 ? k / fz : -((-k - 1) / fz) - 1, q = k - K * fz;   // floor: k = -1 is the last fine plane of coarse plane -1
        const double oz = (q + 0.5) / fz - 0.5;   // offset from the coarse centre, in coarse cells: |oz| < 1/2
        int K2 = oz < 0 ? K - 1 : K + 1;
        if (K2 < -cr || K2 > C.nz + cr - 1) K2 = K;   // beyond the coarse ghosts only with factor 1: weight 0, same value (prolongCell)
        const T wz2 = T(std::fabs(oz)), wz1 = T(1.0 - std::fabs(oz));
        for (int j = 0; j < Ny_; ++j) {
            const T* C1 = C.phi.data() + C.at(0, j, K);
            const T* C2 = C.phi.data() + C.at(0, j, K2);
            for (int I = -cr; I < cnx + cr; ++I) t[I] = lerp2(wz1, C1[I], wz2, C2[I]);
            T* P = F.phi.data() + F.at(0, j, k);
            switch (fx) {
                case 1: prolongRow<1>(P, t, cnx); break;
                case 2: prolongRow<2>(P, t, cnx); break;
                case 3: prolongRow<3>(P, t, cnx); break;
                default: prolongRowAny(P, t, cnx, fx);
            }
            for (int g = 1; g <= R; ++g) {   // fine x ghosts -g and nx - 1 + g: cell p of coarse cell I (floor division)
                const int il = -g, ih = F.nx - 1 + g;
                const int Il = -((g - 1) / fx) - 1, Ih = ih / fx;
                P[il] += prolongCell(t, Il, il - Il * fx, fx, -cr, cnx + cr - 1);
                P[ih] += prolongCell(t, Ih, ih - Ih * fx, fx, -cr, cnx + cr - 1);
            }
        }
    }
    return R;
}

// The coarsest level: gather its rhs on every rank, then a separable DFT (x, then z), one tridiagonal solve in y per mode
// pair (mx, mz), and the inverse DFT for this rank's z block. Mode (0, 0) is singular: its last y value is set to 0, as in
// PoissonFFT (with one cell in y, that one value). Cost O(Ny Nxc Nzc (Nxc + Nzc)) per solve (5x76x5 on 60x76x90).
template <class T>
void PoissonMG::coarseSolve(Level<T>& C) {
    using cd = std::complex<double>;
    const int nx = Nxc_, Nz = Nzc_, nxl = C.nx, nzl = C.nz;
    const long blk = long(nxl) * Ny_ * nzl;
    std::vector<double> mine(static_cast<size_t>(blk));
    for (int k = 0; k < nzl; ++k)
        for (int j = 0; j < Ny_; ++j)
            for (int i = 0; i < nxl; ++i) mine[size_t(i + long(nxl) * (j + long(Ny_) * k))] = C.rhs[size_t(C.at(i, j, k))];
    const int nC = C.px * C.pz;   // the ranks holding the coarsest level
    if (nC > 1) {
        const double t0 = MPI_Wtime();
        MPI_Allgather(mine.data(), int(blk), MPI_DOUBLE, blocks_.data(), int(blk), MPI_DOUBLE, C.comm);
        commSeconds_ += MPI_Wtime() - t0;
        stats.allreduces++;   // a small collective: latency-bound like an all-reduce
    } else {
        std::copy(mine.begin(), mine.end(), blocks_.begin());
    }
    for (int r = 0; r < nC; ++r) {   // block r (in C.comm's rank order) -> its place in the global coarsest grid
        const double* B = blocks_.data() + size_t(r) * size_t(blk);
        const int i0 = cio_[size_t(r)], k0 = cko_[size_t(r)];
        for (int k = 0; k < nzl; ++k)
            for (int j = 0; j < Ny_; ++j)
                for (int i = 0; i < nxl; ++i)
                    gath_[size_t(i0 + i + long(nx) * (j + long(Ny_) * (k0 + k)))] = B[size_t(i + long(nxl) * (j + long(Ny_) * k))];
    }
    auto ex = [&](int m, int i) { return cd(cosx_[size_t(m) * nx + i], sinx_[size_t(m) * nx + i]); };   // exp(+2 pi I m i / nx)
    auto ez = [&](int m, int k) { return cd(cosz_[size_t(m) * Nz + k], sinz_[size_t(m) * Nz + k]); };
    auto at = [&](int m, int j, int k) { return size_t(m + long(nx) * (j + long(Ny_) * k)); };
    // forward: x, then z
    for (int k = 0; k < Nz; ++k)
        for (int j = 0; j < Ny_; ++j) {
            const double* r = gath_.data() + at(0, j, k);
            for (int mx = 0; mx < nx; ++mx) {
                cd s = 0;
                for (int i = 0; i < nx; ++i) s += r[i] * std::conj(ex(mx, i));
                cA_[at(mx, j, k)] = s;
            }
        }
    for (int mz = 0; mz < Nz; ++mz)
        for (int j = 0; j < Ny_; ++j)
            for (int mx = 0; mx < nx; ++mx) {
                cd s = 0;
                for (int k = 0; k < Nz; ++k) s += cA_[at(mx, j, k)] * std::conj(ez(mz, k));
                cB_[at(mx, j, mz)] = s;
            }
    // tridiagonal solve in y per mode pair (real matrix, complex right-hand side)
    for (int mz = 0; mz < Nz; ++mz)
        for (int mx = 0; mx < nx; ++mx) {
            const double lam = lam_[size_t(mx) + size_t(nx) * mz];
            const bool singular = (mx == 0 && mz == 0);
            if (singular && Ny_ == 1) {   // A-061 (A2): one cell in y: the (0, 0) equation is 0 = 0 (compatible rhs); pin it to 0
                cB_[at(mx, 0, mz)] = 0.0;
                continue;
            }
            double m = b_[0] + lam;
            cpc_[0] = c_[0] / m;
            cB_[at(mx, 0, mz)] /= m;
            for (int j = 1; j < Ny_; ++j) {
                if (singular && j == Ny_ - 1) { cB_[at(mx, j, mz)] = 0.0; break; }
                m = b_[size_t(j)] + lam - a_[size_t(j)] * cpc_[size_t(j) - 1];
                cpc_[size_t(j)] = c_[size_t(j)] / m;
                cB_[at(mx, j, mz)] = (cB_[at(mx, j, mz)] - a_[size_t(j)] * cB_[at(mx, j - 1, mz)]) / m;
            }
            for (int j = Ny_ - 2; j >= 0; --j) cB_[at(mx, j, mz)] -= cpc_[size_t(j)] * cB_[at(mx, j + 1, mz)];
        }
    // inverse: z (this rank's z block only), then x (this rank's x block); real part, normalised
    const double norm = 1.0 / (double(nx) * Nz);
    for (int k = 0; k < nzl; ++k) {
        const int kg = C.koff + k;
        for (int j = 0; j < Ny_; ++j)
            for (int mx = 0; mx < nx; ++mx) {
                cd s = 0;
                for (int mz = 0; mz < Nz; ++mz) s += cB_[at(mx, j, mz)] * ez(mz, kg);
                cA_[at(mx, j, k)] = s;
            }
    }
    for (int k = 0; k < nzl; ++k)
        for (int j = 0; j < Ny_; ++j) {
            T* P = C.phi.data() + C.at(0, j, k);
            for (int i = 0; i < nxl; ++i) {
                const int ig = C.ioff + i;
                cd s = 0;
                for (int mx = 0; mx < nx; ++mx) s += cA_[at(mx, j, k)] * ex(mx, ig);
                P[i] = T(norm * s.real());
            }
        }
}

// A-054: the FP32 level l's visit done by the FP64 hierarchy. The whole arrays (ghost rings included) and the ring flags go across,
// so the FP64 cycle starts from the state the FP32 one would have had (rhs restricted, phi zero or the last visit's) and the
// caller's interpolation finds the ghosts it expects. FP32 values convert to FP64 exactly; phi is rounded back once per visit.
void PoissonMG::fp64Cycle(int l) {
    Level<float>& F = lf_[size_t(l)];
    Level<double>& D = lv_[size_t(l)];
    // A-061 (A1): F.rhsRing set means a previous visit of this cycle (W-cycles revisit a level with the same rhs) exchanged D.rhs's
    // first ring, which F.rhs never received: D.rhs is still that rhs with its ring, so it stays. Copying F.rhs over it would put
    // F's stale ring back while the flag says it is fresh (2-deep smoothing then read a wrong rhs on the ghost ring).
    if (!F.rhsRing) std::copy(F.rhs.begin(), F.rhs.end(), D.rhs.begin());
    std::copy(F.phi.begin(), F.phi.end(), D.phi.begin());
    D.phiZero = F.phiZero;
    D.rhsRing = F.rhsRing;
    vcycle(lv_, l);
    std::transform(D.phi.begin(), D.phi.end(), F.phi.begin(), [](double v) { return float(v); });
    F.phiZero = D.phiZero;
    F.rhsRing = D.rhsRing;
}

template <class T>
void PoissonMG::vcycle(std::vector<Level<T>>& lv, int l) {
    Level<T>& L = lv[size_t(l)];
    if (!L.active) return;   // agglomerated onto another rank: this rank waits for the correction (prolongFrom)
    if constexpr (std::is_same_v<T, float>) {
        if (l == fp64From_) {   // A-054: this level and the coarser ones in FP64
            fp64Cycle(l);
            return;
        }
    }
    auto timed = [&](int k, auto&& f) {   // A-020: k's exclusive time (minus the kernels timed inside f, e.g. ghosts)
        const double t0 = tic(), in0 = o_.timers ? innerSeconds() : 0.0;
        f();
        if (o_.timers) kt_[size_t(k)] += MPI_Wtime() - t0 - (innerSeconds() - in0);
    };
    if (size_t(l) + 1 == lv.size()) {
        timed(kCoarse, [&] { coarseSolve(L); });
        return;
    }
    if (L.agg) {   // the level above on fewer ranks, visited once per visit of it (see below) and never smoothed: its phi is
                   // still 0, so its residual is its rhs, and the cycle is the one of the 1-rank hierarchy, gamma included
        timed(kRestrict, [&] {
            L.res = L.rhs;
            restrictTo(lv, l);
        });
        for (int g = 0; g < o_.gamma; ++g) vcycle(lv, l + 1);
        timed(kProlong, [&] { prolongFrom(lv, l + 1); });
        return;
    }
    const bool ca = caLevel(L);   // A-041: one 2-deep exchange per sweep
    auto rhsRing = [&]() {         // A-041: the rhs's first ring, once per new rhs (W-cycles revisit a level with the same rhs)
        if (!L.rhsRing) ghosts(L, L.rhs, 1);
        L.rhsRing = true;
    };
    for (int s = 0; s < o_.pre; ++s) {
        const bool known = s == 0 && L.phiZero;   // A-023: a zero-filled phi has zero ghosts on every rank: no exchange needed
        if (ca) {
            rhsRing();   // in the first sweep with a zero phi, the slot its exchange leaves free
            smoothPairCA(L, 0, !known);
        } else if (o_.fusedSmooth)
            smoothPair(L, 0, known);
        else {
            smooth(L, 0, known);
            smooth(L, 1);
        }
    }
    L.phiZero = false;
    const int rings = interpRings(L, lv[size_t(l) + 1]);   // A-041: 2 rings to be interpolated need them fresh 2 deep first
    if (o_.fusedRestrict && !lv[size_t(l) + 1].agg)
        residualRestrict(lv, l, rings > 1 ? 2 : 1);   // A-031
    else {
        residual(L, L.res, rings > 1 ? 2 : 1);
        timed(kRestrict, [&] { restrictTo(lv, l); });
    }
    const int visits = lv[size_t(l) + 1].agg ? 1 : o_.gamma;   // an agglomerated level repeats the gamma visits itself
    for (int g = 0; g < visits; ++g) vcycle(lv, l + 1);
    int fresh = 0;   // A-039 / A-041: ghost rings of this level the interpolation updated as well
    timed(kProlong, [&] { fresh = prolongFrom(lv, l + 1); });
    for (int s = 0; s < o_.post; ++s) {
        const bool known = s == 0 && fresh >= (ca ? 2 : 1);
        if (known && (L.px > 1 || L.pz > 1)) ++ghostSkips_;   // an exchange that would have sent messages (ghosts(): comm)
        if (ca) {
            rhsRing();
            smoothPairCA(L, 1, !known);
        } else if (o_.fusedSmooth)
            smoothPair(L, 1, known);
        else {
            smooth(L, 1, known);
            smooth(L, 0);
        }
    }
}

void PoissonMG::solve(const Field& rhs, Field& phi, double guessScale, double* sumAlso, int nAlso) {
    solve(RowFn([&rhs](int j, int k, double* row) {
              const double* r = rhs.v.data() + rhs.idx(0, j, k);
              for (int i = 0; i < rhs.n[0]; ++i) row[i] = r[i];
          }),
          phi, guessScale, sumAlso, nAlso);
}

void PoissonMG::solve(const RowFn& rhsRow, Field& phi, double guessScale, double* sumAlso, int nAlso) {
    if (nAlso < 0 || nAlso > kMaxAlso || (nAlso > 0 && !sumAlso)) throw std::invalid_argument("PoissonMG::solve: bad sumAlso");
    const double tS = tic(), in0 = o_.timers ? innerSeconds() : 0.0;   // A-020: the rest of solve() goes to kOther
    Level<double>& L = lv_[0];
    const int nx = L.nx, nz = L.nz;
    const bool zero = !o_.warm || !solved_;
    // A-026: the mixed outer loop's full-array passes, fused where the arithmetic is unchanged (bitwise identical results):
    // (1) with a zero guess the first FP32 cycle's rhs is converted in the copy loop; (2) its correction is assigned (0 + e) instead of
    // a zero fill and an add; (3) at fixed cycles the last cycle's phi += e is folded into the final shift and copy.
    const bool mixZero = o_.mixed && zero;
    const bool e1 = e1Path();   // A-053: implies mixZero (no warm start)
    double rr = 0;
    for (int k = 0; k < nz; ++k)
        for (int j = 0; j < Ny_; ++j) {
            double* R = L.rhs.data() + L.at(0, j, k);
            float* RF = mixZero ? lf_[0].rhs.data() + L.at(0, j, k) : nullptr;
            rhsRow(j, k, R);   // A-032: the caller fills the row (solve(Field) copies it)
            for (int i = 0; i < nx; ++i) rr += R[i] * R[i];
            if (RF)
                for (int i = 0; i < nx; ++i) RF[i] = float(R[i]);
        }
    L.rhsRing = false;   // A-041: a new rhs (the FP32 one is new every cycle, below)
    if (zero) {
        if (!o_.mixed) std::fill(L.phi.begin(), L.phi.end(), 0.0);   // mixed: the first cycle assigns phi (2)
        L.phiZero = true;
    }
    else if (guessScale != 1.0)
        for (double& v : L.phi) v *= guessScale;
    // (3): phi = base + e is left unformed after the last fixed cycle; base is L.phi, or zero if that cycle was also the first (2)
    bool pending = false, pendingZeroBase = false;
    auto topSum = [&]() {
        double s = 0;
        for (int k = 0; k < nz; ++k) {
            const double* P = L.phi.data() + L.at(0, Ny_ - 1, k);
            const float* E = lf_.empty() ? nullptr : lf_[0].phi.data() + L.at(0, Ny_ - 1, k);
            const float* E1 = e1 ? e1_.data() + L.at(0, Ny_ - 1, k) : nullptr;
            if (!pending)
                for (int i = 0; i < nx; ++i) s += P[i];
            else if (pendingZeroBase)
                for (int i = 0; i < nx; ++i) s += 0.0 + double(E[i]);
            else if (E1)   // A-053: base = 0 + e1, the value the FP64 phi would hold
                for (int i = 0; i < nx; ++i) s += (0.0 + double(E1[i])) + double(E[i]);
            else
                for (int i = 0; i < nx; ++i) s += P[i] + double(E[i]);
        }
        return s;
    };
    auto sumSq = [&](const auto& v) {   // over this rank's interior of level 0
        double e = 0;
        for (int k = 0; k < nz; ++k)
            for (int j = 0; j < Ny_; ++j) {
                const auto* E = v.data() + L.at(0, j, k);
                for (int i = 0; i < nx; ++i) e += double(E[i]) * double(E[i]);
            }
        return e;
    };
    double red[3 + kMaxAlso] = {};   // residual^2, rhs^2, sum of phi over the last y row, then sumAlso (A-042): one reduction
    auto also = [&]() {   // the caller's local values into the reduction (again each cycle: the previous one replaced them)
        for (int q = 0; q < nAlso; ++q) red[3 + q] = sumAlso[q];
    };
    int c = 0;
    lastRes_ = 0;
    bool resFresh = false;       // mixed: lf_[0].rhs already holds the residual of the current phi
    for (;;) {
        if (o_.mixed) {          // one FP32 cycle on the correction e of L e = rhs - L phi, then phi += e in FP64
            Level<float>& F = lf_[0];
            if (!(c == 0 && zero) && !resFresh) {   // c == 0 with a zero guess: the copy loop converted the rhs (1)
                if (e1)
                    residualE1(L, F);   // A-053: the second (last) cycle, phi = 0 + e1 with e1 in FP32
                else
                    residual(L, F.rhs);
            }
            std::fill(F.phi.begin(), F.phi.end(), 0.0f);
            F.phiZero = true;
            F.rhsRing = false;
            vcycle(lf_, 0);
            const bool first = c == 0 && zero;
            if (o_.tol <= 0 && c + 1 >= o_.maxCycles) {   // the last fixed cycle: phi += e happens in the final copy (3)
                pending = true;
                pendingZeroBase = first;
            } else if (first && e1) {
                std::swap(F.phi, e1_);   // A-053: e1 kept in FP32 (O(1)); the next cycle's correction goes into the other array
            } else if (first) {
                for (size_t q = 0; q < L.phi.size(); ++q) L.phi[q] = 0.0 + double(F.phi[q]);   // (2); 0 + e keeps -0 as +0
            } else {
                for (size_t q = 0; q < L.phi.size(); ++q) L.phi[q] += double(F.phi[q]);
            }
        } else {
            vcycle(lv_, 0);
        }
        resFresh = false;
        ++c;
        if (o_.tol > 0) {
            if (o_.mixed) {
                residual(L, lf_[0].rhs);
                resFresh = true;
                red[0] = sumSq(lf_[0].rhs);
            } else {
                residual(L, L.res);
                red[0] = sumSq(L.res);
            }
            red[1] = rr;
            red[2] = topSum();
            also();
            const double t0 = MPI_Wtime();
            gSumN(red, 3 + nAlso, d_);
            commSeconds_ += MPI_Wtime() - t0;
            lastRes_ = red[1] > 0 ? std::sqrt(red[0] / red[1]) : 0.0;
            if (lastRes_ <= o_.tol) break;
            if (c >= o_.maxCycles) {
                ++capped_;
                break;
            }
        } else if (c >= o_.maxCycles) {
            red[2] = topSum();
            also();
            const double t0 = MPI_Wtime();
            gSumN(&red[2], 1 + nAlso, d_);
            commSeconds_ += MPI_Wtime() - t0;
            break;
        }
    }
    for (int q = 0; q < nAlso; ++q) sumAlso[q] = red[3 + q];
    const double shift = red[2] / (double(L.NxG) * L.NzG);
    if (!pending) {
        for (int k = 0; k < nz; ++k)
            for (int j = 0; j < Ny_; ++j) {
                double* P = L.phi.data() + L.at(0, j, k);
                for (int i = 0; i < nx; ++i) {
                    P[i] -= shift;
                    phi(i, j, k) = P[i];
                }
            }
    } else {   // (3): the same arithmetic as phi += e, then -= shift; the FP64 phi is kept only for a warm start
        const bool keep = o_.warm;
        for (int k = 0; k < nz; ++k)
            for (int j = 0; j < Ny_; ++j) {
                double* P = L.phi.data() + L.at(0, j, k);
                const float* E = lf_[0].phi.data() + L.at(0, j, k);
                if (e1) {   // A-053 (no warm start, base 0 + e1): ((0 + e1) + e2) - shift, as with the FP64 phi = 0 + e1
                    const float* E1 = e1_.data() + L.at(0, j, k);
                    for (int i = 0; i < nx; ++i) phi(i, j, k) = ((0.0 + double(E1[i])) + double(E[i])) - shift;
                    continue;
                }
                for (int i = 0; i < nx; ++i) {
                    const double v = (pendingZeroBase ? 0.0 + double(E[i]) : P[i] + double(E[i])) - shift;
                    if (keep) P[i] = v;
                    phi(i, j, k) = v;
                }
            }
        if (keep && pendingZeroBase) L.phiZero = false;
    }
    cycles_ += c;
    ++solves_;
    solved_ = true;
    if (o_.timers) {
        const double tot = MPI_Wtime() - tS;
        solveSeconds_ += tot;
        kt_[kOther] += tot - (innerSeconds() - in0);
    }
}

}  // namespace core
