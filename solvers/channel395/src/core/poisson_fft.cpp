#include "poisson_fft.hpp"
#include <cmath>
#include <cstdio>
#include <cstring>
#include <exception>
#include <fstream>
#include <limits>
#include <sstream>

namespace core {

static void fail(const Decomp& d, const char* msg) {
    if (d.rank == 0) std::fprintf(stderr, "PoissonFFT: %s\n", msg);
    MPI_Abort(d.comm, 1);
}

bool fftwFlags(const std::string& plan, unsigned& flags) {   // note FFTW_MEASURE == 0
    if (plan == "estimate") flags = FFTW_ESTIMATE;
    else if (plan == "measure") flags = FFTW_MEASURE;
    else if (plan == "patient") flags = FFTW_PATIENT;
    else if (plan == "exhaustive") flags = FFTW_EXHAUSTIVE;
    else return false;
    return true;
}

// Rank 0 reads the wisdom file (if it exists) and broadcasts it; every rank imports it. Returns the bytes read.
static long importWisdom(const Decomp& d, const std::string& file) {
    std::string w;
    if (d.rank == 0) {
        std::ifstream in(file, std::ios::binary);
        if (in) { std::ostringstream ss; ss << in.rdbuf(); w = ss.str(); }
    }
    long n = long(w.size());
    MPI_Bcast(&n, 1, MPI_LONG, 0, d.comm);
    if (n == 0) return 0;
    if (n > long(std::numeric_limits<int>::max())) fail(d, "the FFTW wisdom file is over 2^31 bytes");   // A-061 (A8): int count
    w.resize(size_t(n));
    MPI_Bcast(&w[0], int(n), MPI_CHAR, 0, d.comm);
    if (!fftw_import_wisdom_from_string(w.c_str())) fail(d, "could not import the FFTW wisdom file");
    return n;
}

// Gathers every rank's wisdom on rank 0, which merges it and writes the file. Returns the bytes written (rank 0).
static long exportWisdom(const Decomp& d, const std::string& file) {
    char* mine = fftw_export_wisdom_to_string();
    const int n = mine ? int(std::strlen(mine)) : 0;
    // A-061 (A8): the per-rank counts and offsets live on rank 0 only (O(P) memory there, not on every rank)
    std::vector<int> counts(d.rank == 0 ? size_t(d.size) : 0), offs(d.rank == 0 ? size_t(d.size) : 0);
    MPI_Gather(&n, 1, MPI_INT, counts.data(), 1, MPI_INT, 0, d.comm);
    std::vector<char> all;
    int fits = 1;   // A-061 (A8): MPI_Gatherv's displacements are int: the sum over ranks must stay below 2^31 bytes
    if (d.rank == 0) {
        long long tot = 0;
        for (int r = 0; r < d.size; ++r) tot += counts[size_t(r)];
        fits = tot <= (long long)std::numeric_limits<int>::max() ? 1 : 0;
        if (fits) {
            tot = 0;
            for (int r = 0; r < d.size; ++r) { offs[size_t(r)] = int(tot); tot += counts[size_t(r)]; }
            all.resize(size_t(tot) + 1);
        } else {
            std::fprintf(stderr, "[rank 0 WARN] FFTW wisdom of all ranks is %lld bytes (over 2^31): only rank 0's is exported to %s\n",
                         tot, file.c_str());
        }
    }
    MPI_Bcast(&fits, 1, MPI_INT, 0, d.comm);
    if (fits) MPI_Gatherv(mine, n, MPI_CHAR, all.data(), counts.data(), offs.data(), MPI_CHAR, 0, d.comm);
    if (mine) fftw_free(mine);
    if (d.rank != 0) return 0;
    for (int r = 1; fits && r < d.size; ++r) {   // rank 0's own wisdom is already in FFTW
        std::string w(all.data() + offs[size_t(r)], size_t(counts[size_t(r)]));
        if (!w.empty()) fftw_import_wisdom_from_string(w.c_str());
    }
    if (!fftw_export_wisdom_to_filename(file.c_str())) return 0;
    std::ifstream in(file, std::ios::binary | std::ios::ate);
    return in ? long(in.tellg()) : 0;
}

PoissonFFT::PoissonFFT(const Decomp& d, double dx, double dz,
                       std::vector<double> a, std::vector<double> b, std::vector<double> c,
                       const FftOptions& fft)
    : a_(std::move(a)), b_(std::move(b)), c_(std::move(c)) {
    for (int k = 0; k < 3; ++k) N_[k] = d.gn[k];
    const int Nx = N_[0], Ny = N_[1], Nz = N_[2];
    const int py = d.dims[1], pz = d.dims[2], cy = d.coords[1], cz = d.coords[2];
    if (d.dims[0] != 1) fail(d, "needs an x-pencil decomposition (1 rank across x)");
    if (int(a_.size()) != Ny || int(b_.size()) != Ny || int(c_.size()) != Ny)
        fail(d, "a, b, c must have Ny entries");
    if (Nx < pz || Nz < py || Ny < py || Nz < pz)
        fail(d, "too many ranks for this mesh (need Nx >= pz, Nz >= py, Nz >= pz, Ny >= py)");

    // Sub-communicators. MPI_Cart_sub orders ranks by the remaining coordinate,
    // so the rank in commZ_ is cz and the rank in commY_ is cy.
    int keepZ[3] = {0, 0, 1}, keepY[3] = {0, 1, 0};
    MPI_Cart_sub(d.comm, keepZ, &commZ_);
    MPI_Cart_sub(d.comm, keepY, &commY_);
    int rz, ry;
    MPI_Comm_rank(commZ_, &rz);
    MPI_Comm_rank(commY_, &ry);
    if (rz != cz || ry != cy) fail(d, "unexpected rank order in a sub-communicator");

    auto boxX = [&](int qy, int qz) {
        Box B; int n, o;
        B.lo[0] = 0; B.n[0] = Nx;
        blockSplit(Ny, py, qy, n, o); B.lo[1] = o; B.n[1] = n;
        blockSplit(Nz, pz, qz, n, o); B.lo[2] = o; B.n[2] = n;
        return B;
    };
    auto boxZ = [&](int qy, int qz) {
        Box B; int n, o;
        blockSplit(Nx, pz, qz, n, o); B.lo[0] = o; B.n[0] = n;
        blockSplit(Ny, py, qy, n, o); B.lo[1] = o; B.n[1] = n;
        B.lo[2] = 0; B.n[2] = Nz;
        return B;
    };
    auto boxY = [&](int qy, int qz) {
        Box B; int n, o;
        blockSplit(Nx, pz, qz, n, o); B.lo[0] = o; B.n[0] = n;
        B.lo[1] = 0; B.n[1] = Ny;
        blockSplit(Nz, py, qy, n, o); B.lo[2] = o; B.n[2] = n;
        return B;
    };
    bx_ = boxX(cy, cz);
    bz_ = boxZ(cy, cz);
    by_ = boxY(cy, cz);
    if (bx_.lo[1] != d.off[1] || bx_.n[1] != d.n[1] || bx_.lo[2] != d.off[2] || bx_.n[2] != d.n[2])
        fail(d, "X layout does not match the decomposition");

    std::vector<Box> sX(pz), dZ(pz), sZ(py), dY(py);
    for (int q = 0; q < pz; ++q) { sX[q] = boxX(cy, q); dZ[q] = boxZ(cy, q); }
    for (int q = 0; q < py; ++q) { sZ[q] = boxZ(q, cz); dY[q] = boxY(q, cz); }
    rXZ_ = std::make_unique<Redistribution>(commZ_, sX, dZ);
    rZY_ = std::make_unique<Redistribution>(commY_, sZ, dY);

    bufX_.resize(bx_.size());
    bufZ_.resize(bz_.size());
    bufY_.resize(by_.size());
    work_.resize(Ny);

    // Eigenvalues of the periodic second difference for half-complex entry m.
    lamX_.resize(Nx);
    lamZ_.resize(Nz);
    for (int m = 0; m < Nx; ++m) { double s = std::sin(M_PI * m / Nx); lamX_[m] = -4.0 * s * s / (dx * dx); }
    for (int m = 0; m < Nz; ++m) { double s = std::sin(M_PI * m / Nz); lamZ_[m] = -4.0 * s * s / (dz * dz); }

    // FFTW plans (FftOptions above). The default, estimate, is deterministic: MEASURE picks the algorithm by
    // timing it, so two processes can get different plans and different round-off, which breaks bitwise
    // restarts (A-001) unless the plans come from saved wisdom (A-002).
    unsigned flags = FFTW_ESTIMATE;
    if (!fftwFlags(fft.plan, flags)) fail(d, "unknown poisson.fftw_plan (estimate | measure | patient | exhaustive)");
    const double t0 = MPI_Wtime();
    if (!fft.wisdom.empty()) wisdomRead_ = importWisdom(d, fft.wisdom);
    const fftw_r2r_kind fwd = FFTW_R2HC, bwd = FFTW_HC2R;
    const int nxLines = bx_.n[1] * bx_.n[2];          // x lines in X: contiguous
    planXf_ = fftw_plan_many_r2r(1, &N_[0], nxLines, bufX_.data(), nullptr, 1, Nx,
                                 bufX_.data(), nullptr, 1, Nx, &fwd, flags);
    planXb_ = fftw_plan_many_r2r(1, &N_[0], nxLines, bufX_.data(), nullptr, 1, Nx,
                                 bufX_.data(), nullptr, 1, Nx, &bwd, flags);
    const int nzLines = bz_.n[0] * bz_.n[1];          // z lines in Z: stride nx*ny
    planZf_ = fftw_plan_many_r2r(1, &N_[2], nzLines, bufZ_.data(), nullptr, nzLines, 1,
                                 bufZ_.data(), nullptr, nzLines, 1, &fwd, flags);
    planZb_ = fftw_plan_many_r2r(1, &N_[2], nzLines, bufZ_.data(), nullptr, nzLines, 1,
                                 bufZ_.data(), nullptr, nzLines, 1, &bwd, flags);
    if (!planXf_ || !planXb_ || !planZf_ || !planZb_) fail(d, "FFTW planning failed");
    planSeconds_ = MPI_Wtime() - t0;
    if (!fft.wisdom.empty() && wisdomRead_ == 0 && flags != FFTW_ESTIMATE) wisdomWritten_ = exportWisdom(d, fft.wisdom);
}

PoissonFFT::~PoissonFFT() {
    for (fftw_plan p : {planXf_, planXb_, planZf_, planZb_})
        if (p) fftw_destroy_plan(p);
    // A-061 (A3), as Decomp (A-056): MPI_Comm_free is collective, so not while an exception unwinds on this rank only (main's
    // handler aborts every rank instead), and not after MPI_Finalize.
    int fin = 0;
    MPI_Finalized(&fin);
    if (fin || std::uncaught_exceptions() > 0) return;
    if (commZ_ != MPI_COMM_NULL) MPI_Comm_free(&commZ_);
    if (commY_ != MPI_COMM_NULL) MPI_Comm_free(&commY_);
}

// One tridiagonal solve (Thomas algorithm) per (mx, mz) line of the Y layout.
// Mode (0,0) is singular: its last pivot is zero, so phi[Ny-1] = 0 there (with one cell in y, that one value).
void PoissonFFT::tridiagonal() {
    const int Ny = N_[1], nx = by_.n[0];
    const double scale = 1.0 / (double(N_[0]) * N_[2]);   // undo FFTW's unnormalised transforms
    double* cp = work_.data();
    for (int k = 0; k < by_.n[2]; ++k)
        for (int i = 0; i < nx; ++i) {
            const int mx = by_.lo[0] + i, mz = by_.lo[2] + k;
            const double lam = lamX_[mx] + lamZ_[mz];
            const bool singular = (mx == 0 && mz == 0);
            double* r = bufY_.data() + i + long(nx) * Ny * k;   // r[j * nx] is row j
            if (singular && Ny == 1) {   // A-061 (A2): one cell in y: the (0, 0) equation is 0 = 0 (compatible rhs); pin it to 0
                r[0] = 0.0;
                continue;
            }
            // forward elimination
            double m = b_[0] + lam;
            cp[0] = c_[0] / m;
            r[0] = r[0] * scale / m;
            for (int j = 1; j < Ny; ++j) {
                m = b_[j] + lam - a_[j] * cp[j - 1];
                double rj = r[long(j) * nx] * scale - a_[j] * r[long(j - 1) * nx];
                if (singular && j == Ny - 1) { r[long(j) * nx] = 0.0; break; }
                cp[j] = c_[j] / m;
                r[long(j) * nx] = rj / m;
            }
            // back substitution
            for (int j = Ny - 2; j >= 0; --j) r[long(j) * nx] -= cp[j] * r[long(j + 1) * nx];
        }
}

void PoissonFFT::solve(const Field& rhs, Field& phi) {
    const int Nx = N_[0];
    for (int k = 0; k < bx_.n[2]; ++k)
        for (int j = 0; j < bx_.n[1]; ++j)
            for (int i = 0; i < Nx; ++i) bufX_[i + long(Nx) * (j + long(bx_.n[1]) * k)] = rhs(i, j, k);

    fftw_execute(planXf_);
    double t0 = MPI_Wtime();
    rXZ_->run(bufX_.data(), bufZ_.data());
    double t1 = MPI_Wtime();
    transposeSeconds_ += t1 - t0;
    fftw_execute(planZf_);
    t0 = MPI_Wtime();
    rZY_->run(bufZ_.data(), bufY_.data());
    t1 = MPI_Wtime();
    transposeSeconds_ += t1 - t0;
    tridiagonal();
    t0 = MPI_Wtime();
    rZY_->runBack(bufY_.data(), bufZ_.data());
    t1 = MPI_Wtime();
    transposeSeconds_ += t1 - t0;
    fftw_execute(planZb_);
    t0 = MPI_Wtime();
    rXZ_->runBack(bufZ_.data(), bufX_.data());
    t1 = MPI_Wtime();
    transposeSeconds_ += t1 - t0;
    fftw_execute(planXb_);

    for (int k = 0; k < bx_.n[2]; ++k)
        for (int j = 0; j < bx_.n[1]; ++j)
            for (int i = 0; i < Nx; ++i) phi(i, j, k) = bufX_[i + long(Nx) * (j + long(bx_.n[1]) * k)];
}

}  // namespace core
