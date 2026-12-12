// Direct solver for the pressure equation  L phi = r  (notes/08 §5).
//
// Valid for a box that is periodic and uniformly spaced in x and z, and bounded
// in y with zero-flux (Neumann) walls; y may be graded. Then Fourier modes in x
// and z diagonalise L, leaving one tridiagonal system in y per mode pair. No
// iterations, so no global reductions: only 4 transposes per solve.
//
// Layouts (global boxes, data stored x fastest, no ghosts), on a 1 x py x pz
// rank grid with coordinates (0, cy, cz):
//   X: x whole,        y block cy of py, z block cz of pz   (the solver's main layout)
//   Z: x block cz of pz, y block cy of py, z whole           (X->Z among ranks sharing cy)
//   Y: x block cz of pz, y whole,        z block cy of py    (Z->Y among ranks sharing cz)
#pragma once
#include <fftw3.h>
#include <memory>
#include <string>
#include <vector>
#include "decomp.hpp"
#include "field.hpp"
#include "transpose.hpp"

namespace core {

// FFTW planning (CLAUDE.md rule 10: runtime config, not hard-coded; A-002).
//   plan:   estimate | measure | patient | exhaustive. estimate is deterministic, so restarts are bitwise without wisdom.
//   wisdom: optional file. Rank 0 reads it if it exists and broadcasts it (one reader at any scale). Plans found there
//           are reused, which keeps measure/patient runs bitwise reproducible. If the file does not exist and plan is
//           not estimate, every rank's wisdom is gathered on rank 0 and written there after planning (once).
struct FftOptions {
    std::string plan = "estimate";
    std::string wisdom;
};
bool fftwFlags(const std::string& plan, unsigned& flags);   // the FFTW flag for a plan name; false if unknown

class PoissonFFT {
public:
    // d: x-pencil decomposition (d.dims[0] must be 1).
    // dx, dz: the uniform spacings. a, b, c (size Ny): the y part of L in row j is
    //   a[j]*phi[j-1] + b[j]*phi[j] + c[j]*phi[j+1],  with a[0] = c[Ny-1] = 0 (walls).
    PoissonFFT(const Decomp& d, double dx, double dz,
               std::vector<double> a, std::vector<double> b, std::vector<double> c,
               const FftOptions& fft = {});
    double planSeconds() const { return planSeconds_; }    // wall time spent in FFTW planning (this rank)
    long wisdomRead() const { return wisdomRead_; }         // bytes of wisdom imported (0: none)
    long wisdomWritten() const { return wisdomWritten_; }   // bytes written to the wisdom file (rank 0; 0: none)
    double transposeSeconds() const { return transposeSeconds_; }   // wall time in the 4 transposes of all solves so far (this rank)
    ~PoissonFFT();
    PoissonFFT(const PoissonFFT&) = delete;
    PoissonFFT& operator=(const PoissonFFT&) = delete;

    // rhs: a field in the X layout (its interior is read). phi: receives the
    // solution in its interior; ghosts are not touched (exchange them after).
    // The solution has an arbitrary constant: the mean of mode (0,0) is fixed
    // by setting its last y value to 0.
    void solve(const Field& rhs, Field& phi);

    // For tests: the layouts and the transposes between them.
    const Box& boxX() const { return bx_; }
    const Box& boxZ() const { return bz_; }
    const Box& boxY() const { return by_; }
    void xToZ(const double* x, double* z) { rXZ_->run(x, z); }
    void zToX(const double* z, double* x) { rXZ_->runBack(z, x); }
    void zToY(const double* z, double* y) { rZY_->run(z, y); }
    void yToZ(const double* y, double* z) { rZY_->runBack(y, z); }

private:
    void tridiagonal();
    int N_[3];
    Box bx_, bz_, by_;
    MPI_Comm commZ_ = MPI_COMM_NULL, commY_ = MPI_COMM_NULL;
    std::unique_ptr<Redistribution> rXZ_, rZY_;
    std::vector<double> bufX_, bufZ_, bufY_, lamX_, lamZ_, a_, b_, c_, work_;
    // FFTW plans: forward (R2HC) and backward (HC2R) along x in X, along z in Z.
    fftw_plan planXf_ = nullptr, planXb_ = nullptr, planZf_ = nullptr, planZb_ = nullptr;
    double planSeconds_ = 0, transposeSeconds_ = 0;
    long wisdomRead_ = 0, wisdomWritten_ = 0;
};

}  // namespace core
