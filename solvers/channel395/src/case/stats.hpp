// Turbulence statistics for the channel (docs/design/channel395-v0.md §8): time and x-z plane
// averages per cell row j, at cell centres.
//
// Each sample adds, for every local cell, the centre values
//   u = (u_i + u_{i+1})/2,  v = (v_j + v_{j+1})/2,  w = (w_k + w_{k+1})/2,
// and their products, to running sums per local row. The averaging window is
// split in two halves (ADR-0007): samples and forces go to half 1 until
// split() is called, then to half 2. The full window is the sum of both.
// Nothing is communicated until write(): then one MPI_Reduce collects the rows
// of both halves on rank 0, which writes
//   profiles.dat    full window, raw (uncentred) moments per row, both walls: tools/profiles.py
//   profile.csv     full window in the profile CSV contract (docs/validation-protocol.md §3):
//                   centred moments, folded onto the lower wall, u_tau from the mean driving force
//   profile_h1.csv, profile_h2.csv   the same for each half (only if halves = true and both have samples)
#pragma once
#include <string>
#include <vector>
#include "channel.hpp"

namespace chan {

class Stats {
public:
    // UUF, WWF, VF, VVF (O-019): moments of the face values themselves, without the two-point centre average that the other
    // moments use (which filters the variance); u, w at their own faces (same y as the centre), v at its y-face j - 1/2.
    // Written as profile_face*.csv.
    enum Q { U, V, W, UU, VV, WW, UV, UW, VW, NUT, UUF, WWF, VF, VVF, NQ };   // columns, in this order

    Stats(const core::Decomp& d, const Grid& g);
    void begin(double t);      // start of the averaging window
    void split(double t);      // from now on, samples and forces go to the second half
    // wt: the weight of this sample, i.e. the time it represents (1 with a fixed dt; the elapsed time with an adaptive dt, A-007).
    void sample(Channel& c, double wt = 1.0);   // fills c's ghosts first (one halo exchange) + one reduction (wall shear)
    void addForce(double f, double t, double wt = 1.0);   // every step; t = time at the end of the step; wt = its weight (dt)
    // Collective. `solver` goes into the CSV header. Writes the halves only if `halves` is true and both
    // halves have samples. Returns true if the half files were written (rank 0; false elsewhere).
    bool write(const std::string& dir, const Channel& c, const std::string& solver, bool halves) const;
    long samples() const { return w_[0].nSample + w_[1].nSample; }
    long samples(int half) const { return w_[half].nSample; }
    double meanForce() const;   // over the whole window so far

private:
    struct Window {
        std::vector<double> sum;   // [j * NQ + q], local rows
        double wallSum = 0, forceSum = 0, t0 = 0, t1 = 0;
        long nSample = 0, nForce = 0;
        double wSample = 0, wForce = 0;   // sums of the weights
    };
    // Rank 0: writes one window (global rows in `all`) as a profile CSV.
    // face: uu, vv, ww from the face values (UUF, WWF; VF, VVF interpolated to the centres) instead of the centre averages.
    void writeCsv(const std::string& path, const double* all, const Window& w, const Channel& c,
                  const std::string& solver, const char* label, bool face = false) const;

    const core::Decomp& d_;
    const Grid& g_;
    Window w_[2];
    int cur_ = 0;
};

}  // namespace chan
