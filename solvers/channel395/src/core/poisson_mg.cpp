#include "poisson_mg.hpp"
#include <algorithm>
#include <cmath>
#include <complex>
#include <cstdio>
#include <initializer_list>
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
        o_.gamma < 1 || o_.gamma > 2 || o_.maxFactor < 2)
        fail(d, "bad options (need mg_max_cycles >= 1, mg_pre + mg_post >= 1, mg_tol >= 0, mg_aniso >= 1, mg_gamma 1 or 2, "
                "mg_max_factor >= 2)");

    // The hierarchy: coarsen x and/or z by their smallest factor while a direction's spacing is within aniso x the smallest
    // coarsenable spacing (semi-coarsening for the x-z anisotropy); y is never coarsened (the smoother solves y lines exactly).
    double hx = dx, hz = dz;
    Level L0;
    L0.nx = d.n[0];
    L0.nz = d.n[2];
    L0.NxG = d.gn[0];
    L0.NzG = d.gn[2];
    L0.ioff = d.off[0];
    L0.koff = d.off[2];
    lv_.push_back(L0);
    std::vector<double> hxs{hx}, hzs{hz};
    for (;;) {
        Level& L = lv_.back();
        int fx = smallestFactor(L.nx, o_.maxFactor), fz = smallestFactor(L.nz, o_.maxFactor);
        if (fx == 1 && fz == 1 && long(L.NxG) * L.NzG > 64) {   // still large: accept a bigger factor rather than stop
            fx = smallestFactor(L.nx, 7);
            fz = smallestFactor(L.nz, 7);
        }
        if (fx == 1 && fz == 1) break;
        double hmin = 1e300;
        if (fx > 1) hmin = std::min(hmin, hx);
        if (fz > 1) hmin = std::min(hmin, hz);
        L.fx = (fx > 1 && hx < o_.aniso * hmin * (1 + 1e-12)) ? fx : 1;
        L.fz = (fz > 1 && hz < o_.aniso * hmin * (1 + 1e-12)) ? fz : 1;
        Level C;
        C.nx = L.nx / L.fx;
        C.nz = L.nz / L.fz;
        C.NxG = L.NxG / L.fx;
        C.NzG = L.NzG / L.fz;
        C.ioff = L.ioff / L.fx;
        C.koff = L.koff / L.fz;
        hx *= L.fx;
        hz *= L.fz;
        hxs.push_back(hx);
        hzs.push_back(hz);
        lv_.push_back(C);
    }
    for (size_t l = 0; l < lv_.size(); ++l) {
        Level& L = lv_[l];
        L.cx = L.NxG > 1 ? 1.0 / (hxs[l] * hxs[l]) : 0.0;
        L.cz = L.NzG > 1 ? 1.0 / (hzs[l] * hzs[l]) : 0.0;
        L.sx = L.nx + 2;
        L.sp = L.sx * Ny_;
        const size_t n = size_t(L.sp) * size_t(L.nz + 2);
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
    // Coarsest grid: gathered on every rank and solved by Fourier in x, z + a tridiagonal solve in y per mode pair.
    const Level& C = lv_.back();
    Nxc_ = C.NxG;
    Nzc_ = C.NzG;
    if (long(Nxc_) * Nzc_ > 4096)
        fail(d, "coarsest grid too large (x or z has a large prime factor, or too many ranks without agglomeration; raise "
                "mg_max_factor or use fewer ranks)");
    gath_.assign(size_t(Nxc_) * Ny_ * Nzc_, 0.0);
    blocks_.assign(size_t(d.size) * size_t(C.nx) * Ny_ * size_t(C.nz), 0.0);
    cio_.resize(size_t(d.size));
    cko_.resize(size_t(d.size));
    for (int r = 0; r < d.size; ++r) {   // every rank's coarsest block, at its global offset (all blocks have the same size)
        int co[3];
        MPI_Cart_coords(d.comm, r, 3, co);
        cio_[size_t(r)] = co[0] * C.nx;
        cko_[size_t(r)] = co[2] * C.nz;
    }
    xs_.assign(2 * size_t(Ny_) * size_t(L0.nz), 0.0);
    xr_.assign(2 * size_t(Ny_) * size_t(L0.nz), 0.0);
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

PoissonMG::~PoissonMG() = default;

std::string PoissonMG::describe() const {
    std::string s;
    for (size_t l = 0; l < lv_.size(); ++l) {
        char b[64];
        std::snprintf(b, sizeof b, "%s%dx%dx%d", l ? " > " : "", lv_[l].NxG, Ny_, lv_[l].NzG);
        s += b;
    }
    return s;
}

// Ghosts of f on level L: x first (periodic local copy with px == 1, else one packed face per side), then whole z planes
// (x ghosts included, so corners are right).
void PoissonMG::ghosts(Level& L, std::vector<double>& f) {
    const int nx = L.nx;
    bool comm = false;
    double t0 = 0;
    if (px_ == 1) {
        for (int k = 0; k < L.nz; ++k)
            for (int j = 0; j < Ny_; ++j) {
                double* r = f.data() + L.at(0, j, k);
                r[-1] = r[nx - 1];
                r[nx] = r[0];
            }
    } else {
        const long m = long(Ny_) * L.nz;   // values per x face
        double *sLo = xs_.data(), *sHi = xs_.data() + m, *rLo = xr_.data(), *rHi = xr_.data() + m;
        long q = 0;
        for (int k = 0; k < L.nz; ++k)
            for (int j = 0; j < Ny_; ++j, ++q) {
                const double* r = f.data() + L.at(0, j, k);
                sLo[q] = r[0];
                sHi[q] = r[nx - 1];
            }
        t0 = MPI_Wtime();
        MPI_Sendrecv(sHi, int(m), MPI_DOUBLE, d_.nbr[0][1], 23, rLo, int(m), MPI_DOUBLE, d_.nbr[0][0], 23, d_.comm,
                     MPI_STATUS_IGNORE);
        MPI_Sendrecv(sLo, int(m), MPI_DOUBLE, d_.nbr[0][0], 24, rHi, int(m), MPI_DOUBLE, d_.nbr[0][1], 24, d_.comm,
                     MPI_STATUS_IGNORE);
        commSeconds_ += MPI_Wtime() - t0;
        q = 0;
        for (int k = 0; k < L.nz; ++k)
            for (int j = 0; j < Ny_; ++j, ++q) {
                double* r = f.data() + L.at(0, j, k);
                r[-1] = rLo[q];
                r[nx] = rHi[q];
            }
        comm = true;
        stats.haloMsgs += 2;
        stats.haloBytes += 2 * m * long(sizeof(double));
    }
    double* lowGhost = f.data() + L.at(-1, 0, -1);
    double* first = f.data() + L.at(-1, 0, 0);
    double* lastP = f.data() + L.at(-1, 0, L.nz - 1);
    double* highGhost = f.data() + L.at(-1, 0, L.nz);
    if (pz_ == 1) {
        std::copy(lastP, lastP + L.sp, lowGhost);
        std::copy(first, first + L.sp, highGhost);
    } else {
        t0 = MPI_Wtime();
        MPI_Sendrecv(lastP, int(L.sp), MPI_DOUBLE, d_.nbr[2][1], 21, lowGhost, int(L.sp), MPI_DOUBLE, d_.nbr[2][0], 21, d_.comm,
                     MPI_STATUS_IGNORE);
        MPI_Sendrecv(first, int(L.sp), MPI_DOUBLE, d_.nbr[2][0], 22, highGhost, int(L.sp), MPI_DOUBLE, d_.nbr[2][1], 22, d_.comm,
                     MPI_STATUS_IGNORE);
        commSeconds_ += MPI_Wtime() - t0;
        comm = true;
        stats.haloMsgs += 2;
        stats.haloBytes += 2 * L.sp * long(sizeof(double));
    }
    if (comm) stats.haloCalls++;
}

// One colour of y-line Gauss-Seidel: every line (i, k) with (global i + global k) % 2 == colour is solved exactly in y with its
// x and z neighbours (all of the other colour, or ghosts copied before the sweep) on the right-hand side.
void PoissonMG::smooth(Level& L, int colour) {
    ghosts(L, L.phi);
    const int nx = L.nx;
    const long sx = L.sx, sp = L.sp;
    const double cx = L.cx, cz = L.cz;
    const double* a = a_.data();
    const double* inv = L.inv.data();
    const double* cp = L.cp.data();
    for (int k = 0; k < L.nz; ++k) {
        const int i0 = (colour + L.ioff + L.koff + k) & 1;
        if (i0 >= nx) continue;
        double* P = L.phi.data() + L.at(0, 0, k);
        const double* R = L.rhs.data() + L.at(0, 0, k);
        for (int i = i0; i < nx; i += 2)
            P[i] = (R[i] - cx * (P[i - 1] + P[i + 1]) - cz * (P[i - sp] + P[i + sp])) * inv[0];
        for (int j = 1; j < Ny_; ++j) {
            double* Pj = P + sx * j;
            const double* Rj = R + sx * j;
            const double aj = a[j], ij = inv[j];
            for (int i = i0; i < nx; i += 2)
                Pj[i] = (Rj[i] - cx * (Pj[i - 1] + Pj[i + 1]) - cz * (Pj[i - sp] + Pj[i + sp]) - aj * Pj[i - sx]) * ij;
        }
        for (int j = Ny_ - 2; j >= 0; --j) {
            double* Pj = P + sx * j;
            const double cj = cp[j];
            for (int i = i0; i < nx; i += 2) Pj[i] -= cj * Pj[i + sx];
        }
    }
}

void PoissonMG::residual(Level& L) {
    ghosts(L, L.phi);
    const int nx = L.nx;
    const long sx = L.sx, sp = L.sp;
    const double cx = L.cx, cz = L.cz, diag = -2.0 * (cx + cz);
    for (int k = 0; k < L.nz; ++k)
        for (int j = 0; j < Ny_; ++j) {
            const double* P = L.phi.data() + L.at(0, j, k);
            const double* R = L.rhs.data() + L.at(0, j, k);
            double* E = L.res.data() + L.at(0, j, k);
            const double aj = a_[size_t(j)], bj = b_[size_t(j)] + diag, cj = c_[size_t(j)];
            const bool lo = j > 0, hi = j < Ny_ - 1;
            for (int i = 0; i < nx; ++i) {
                double l = cx * (P[i - 1] + P[i + 1]) + cz * (P[i - sp] + P[i + sp]) + bj * P[i];
                if (lo) l += aj * P[i - sx];
                if (hi) l += cj * P[i + sx];
                E[i] = R[i] - l;
            }
        }
}

// Level l's residual -> level l+1's rhs (cell averages); level l+1's phi = 0.
void PoissonMG::restrictTo(int l) {
    Level& F = lv_[size_t(l)];
    Level& C = lv_[size_t(l) + 1];
    const int fx = F.fx, fz = F.fz;
    const double w = 1.0 / (fx * fz);
    std::fill(C.phi.begin(), C.phi.end(), 0.0);
    for (int K = 0; K < C.nz; ++K)
        for (int j = 0; j < Ny_; ++j) {
            double* Rc = C.rhs.data() + C.at(0, j, K);
            for (int I = 0; I < C.nx; ++I) {
                double s = 0;
                for (int q = 0; q < fz; ++q) {
                    const double* E = F.res.data() + F.at(I * fx, j, K * fz + q);
                    for (int p = 0; p < fx; ++p) s += E[p];
                }
                Rc[I] = w * s;
            }
        }
}

// Level l+1's phi -> added to level l's phi, by linear interpolation in x and z between coarse cell centres.
void PoissonMG::prolongFrom(int l) {
    Level& F = lv_[size_t(l) - 1];
    Level& C = lv_[size_t(l)];
    ghosts(C, C.phi);
    const int fx = F.fx, fz = F.fz;
    for (int k = 0; k < F.nz; ++k) {
        const int K = k / fz, q = k % fz;
        const double oz = (q + 0.5) / fz - 0.5;   // offset from the coarse centre, in coarse cells: |oz| < 1/2
        const int K2 = oz < 0 ? K - 1 : K + 1;
        const double wz2 = std::fabs(oz), wz1 = 1.0 - wz2;
        for (int j = 0; j < Ny_; ++j) {
            const double* C1 = C.phi.data() + C.at(0, j, K);
            const double* C2 = C.phi.data() + C.at(0, j, K2);
            double* P = F.phi.data() + F.at(0, j, k);
            for (int i = 0; i < F.nx; ++i) {
                const int I = i / fx, p = i % fx;
                const double ox = (p + 0.5) / fx - 0.5;
                const int I2 = ox < 0 ? I - 1 : I + 1;
                const double wx2 = std::fabs(ox), wx1 = 1.0 - wx2;
                P[i] += wz1 * (wx1 * C1[I] + wx2 * C1[I2]) + wz2 * (wx1 * C2[I] + wx2 * C2[I2]);
            }
        }
    }
}

// The coarsest level: gather its rhs on every rank, then a separable DFT (x, then z), one tridiagonal solve in y per mode
// pair (mx, mz), and the inverse DFT for this rank's z block. Mode (0, 0) is singular: its last y value is set to 0, as in
// PoissonFFT. Cost O(Ny Nxc Nzc (Nxc + Nzc)) per solve (5x76x5 on 60x76x90).
void PoissonMG::coarseSolve() {
    using cd = std::complex<double>;
    Level& C = lv_.back();
    const int nx = Nxc_, Nz = Nzc_, nxl = C.nx, nzl = C.nz;
    const long blk = long(nxl) * Ny_ * nzl;
    std::vector<double> mine(static_cast<size_t>(blk));
    for (int k = 0; k < nzl; ++k)
        for (int j = 0; j < Ny_; ++j)
            for (int i = 0; i < nxl; ++i) mine[size_t(i + long(nxl) * (j + long(Ny_) * k))] = C.rhs[size_t(C.at(i, j, k))];
    if (d_.size > 1) {
        const double t0 = MPI_Wtime();
        MPI_Allgather(mine.data(), int(blk), MPI_DOUBLE, blocks_.data(), int(blk), MPI_DOUBLE, d_.comm);
        commSeconds_ += MPI_Wtime() - t0;
        stats.allreduces++;   // a small global collective: latency-bound like an all-reduce
    } else {
        std::copy(mine.begin(), mine.end(), blocks_.begin());
    }
    for (int r = 0; r < d_.size; ++r) {   // rank r's block -> its place in the global coarsest grid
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
            double* P = C.phi.data() + C.at(0, j, k);
            for (int i = 0; i < nxl; ++i) {
                const int ig = C.ioff + i;
                cd s = 0;
                for (int mx = 0; mx < nx; ++mx) s += cA_[at(mx, j, k)] * ex(mx, ig);
                P[i] = norm * s.real();
            }
        }
}

void PoissonMG::vcycle(int l) {
    if (size_t(l) + 1 == lv_.size()) {
        coarseSolve();
        return;
    }
    Level& L = lv_[size_t(l)];
    for (int s = 0; s < o_.pre; ++s) {
        smooth(L, 0);
        smooth(L, 1);
    }
    residual(L);
    restrictTo(l);
    for (int g = 0; g < o_.gamma; ++g) vcycle(l + 1);
    prolongFrom(l + 1);
    for (int s = 0; s < o_.post; ++s) {
        smooth(L, 1);
        smooth(L, 0);
    }
}

void PoissonMG::solve(const Field& rhs, Field& phi, double guessScale) {
    Level& L = lv_[0];
    const int nx = L.nx, nz = L.nz;
    double rr = 0;
    for (int k = 0; k < nz; ++k)
        for (int j = 0; j < Ny_; ++j) {
            double* R = L.rhs.data() + L.at(0, j, k);
            for (int i = 0; i < nx; ++i) {
                R[i] = rhs(i, j, k);
                rr += R[i] * R[i];
            }
        }
    if (!o_.warm || solves_ == 0)
        std::fill(L.phi.begin(), L.phi.end(), 0.0);
    else if (guessScale != 1.0)
        for (double& v : L.phi) v *= guessScale;
    auto topSum = [&]() {
        double s = 0;
        for (int k = 0; k < nz; ++k) {
            const double* P = L.phi.data() + L.at(0, Ny_ - 1, k);
            for (int i = 0; i < nx; ++i) s += P[i];
        }
        return s;
    };
    double red[3] = {0, 0, 0};   // residual^2, rhs^2, sum of phi over the last y row: one reduction
    int c = 0;
    lastRes_ = 0;
    for (;;) {
        vcycle(0);
        ++c;
        if (o_.tol > 0) {
            residual(L);
            double ee = 0;
            for (int k = 0; k < nz; ++k)
                for (int j = 0; j < Ny_; ++j) {
                    const double* E = L.res.data() + L.at(0, j, k);
                    for (int i = 0; i < nx; ++i) ee += E[i] * E[i];
                }
            red[0] = ee;
            red[1] = rr;
            red[2] = topSum();
            const double t0 = MPI_Wtime();
            gSumN(red, 3, d_);
            commSeconds_ += MPI_Wtime() - t0;
            lastRes_ = red[1] > 0 ? std::sqrt(red[0] / red[1]) : 0.0;
            if (lastRes_ <= o_.tol) break;
            if (c >= o_.maxCycles) {
                ++capped_;
                break;
            }
        } else if (c >= o_.maxCycles) {
            red[2] = topSum();
            const double t0 = MPI_Wtime();
            gSumN(&red[2], 1, d_);
            commSeconds_ += MPI_Wtime() - t0;
            break;
        }
    }
    const double shift = red[2] / (double(L.NxG) * L.NzG);
    for (int k = 0; k < nz; ++k)
        for (int j = 0; j < Ny_; ++j) {
            double* P = L.phi.data() + L.at(0, j, k);
            for (int i = 0; i < nx; ++i) {
                P[i] -= shift;
                phi(i, j, k) = P[i];
            }
        }
    cycles_ += c;
    ++solves_;
}

}  // namespace core
