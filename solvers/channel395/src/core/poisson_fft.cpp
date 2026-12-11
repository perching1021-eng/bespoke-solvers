#include "poisson_fft.hpp"
#include <cmath>
#include <cstdio>

namespace core {

static void fail(const Decomp& d, const char* msg) {
    if (d.rank == 0) std::fprintf(stderr, "PoissonFFT: %s\n", msg);
    MPI_Abort(d.comm, 1);
}

PoissonFFT::PoissonFFT(const Decomp& d, double dx, double dz,
                       std::vector<double> a, std::vector<double> b, std::vector<double> c)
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

    // FFTW plans. FFTW_ESTIMATE, not FFTW_MEASURE: MEASURE picks the algorithm by timing it, so two
    // processes can get different plans and different round-off, which breaks bitwise restarts
    // (A-001). If timing shows MEASURE is clearly faster, use it with saved wisdom instead (A-002).
    const unsigned flags = FFTW_ESTIMATE;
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
}

PoissonFFT::~PoissonFFT() {
    for (fftw_plan p : {planXf_, planXb_, planZf_, planZb_})
        if (p) fftw_destroy_plan(p);
    if (commZ_ != MPI_COMM_NULL) MPI_Comm_free(&commZ_);
    if (commY_ != MPI_COMM_NULL) MPI_Comm_free(&commY_);
}

// One tridiagonal solve (Thomas algorithm) per (mx, mz) line of the Y layout.
// Mode (0,0) is singular: its last pivot is zero, so phi[Ny-1] = 0 there.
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
    rXZ_->run(bufX_.data(), bufZ_.data());
    fftw_execute(planZf_);
    rZY_->run(bufZ_.data(), bufY_.data());
    tridiagonal();
    rZY_->runBack(bufY_.data(), bufZ_.data());
    fftw_execute(planZb_);
    rXZ_->runBack(bufZ_.data(), bufX_.data());
    fftw_execute(planXb_);

    for (int k = 0; k < bx_.n[2]; ++k)
        for (int j = 0; j < bx_.n[1]; ++j)
            for (int i = 0; i < Nx; ++i) phi(i, j, k) = bufX_[i + long(Nx) * (j + long(bx_.n[1]) * k)];
}

}  // namespace core
