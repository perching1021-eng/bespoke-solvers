// Turbulence statistics for the channel (notes/08 §8): time and x-z plane
// averages per cell row j, at cell centres.
//
// Each sample adds, for every local cell, the centre values
//   u = (u_i + u_{i+1})/2,  v = (v_j + v_{j+1})/2,  w = (w_k + w_{k+1})/2,
// and their products, to running sums per local row. Nothing is communicated
// until write(): then one MPI_Reduce collects the rows on rank 0, which
// writes a text table. The means are over all samples and the whole plane.
#pragma once
#include <string>
#include <vector>
#include "channel.hpp"

namespace chan {

class Stats {
public:
    enum Q { U, V, W, UU, VV, WW, UV, UW, VW, NUT, NQ };   // columns, in this order

    Stats(const core::Decomp& d, const Grid& g);
    void sample(Channel& c);   // fills c's ghosts first (one halo exchange)
    void addForce(double f) { forceSum_ += f; ++nForce_; }   // every step
    // Collective. Writes the profile table; header lines start with '#'.
    void write(const std::string& path, const Channel& c, double tStart) const;
    long samples() const { return nSample_; }

private:
    const core::Decomp& d_;
    const Grid& g_;
    std::vector<double> sum_;   // [j * NQ + q], local rows
    double wallSum_ = 0, forceSum_ = 0;
    long nSample_ = 0, nForce_ = 0;
};

}  // namespace chan
