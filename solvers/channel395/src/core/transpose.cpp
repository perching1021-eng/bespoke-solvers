#include "transpose.hpp"
#include <algorithm>
#include "comm.hpp"

namespace core {

Box intersect(const Box& a, const Box& b) {
    Box r;
    for (int d = 0; d < 3; ++d) {
        int lo = std::max(a.lo[d], b.lo[d]);
        int hi = std::min(a.lo[d] + a.n[d], b.lo[d] + b.n[d]);
        r.lo[d] = lo;
        r.n[d] = std::max(0, hi - lo);
    }
    return r;
}

// Visit every global index of box I (k, then j, then i fastest), giving the
// offset of that cell inside the storage of box B (which contains I).
template <class F>
static void forBox(const Box& I, const Box& B, F f) {
    for (int k = I.lo[2]; k < I.lo[2] + I.n[2]; ++k)
        for (int j = I.lo[1]; j < I.lo[1] + I.n[1]; ++j) {
            long base = (I.lo[0] - B.lo[0]) + long(B.n[0]) * ((j - B.lo[1]) + long(B.n[1]) * (k - B.lo[2]));
            for (int i = 0; i < I.n[0]; ++i) f(base + i);
        }
}

Redistribution::Redistribution(MPI_Comm comm, std::vector<Box> srcBoxes, std::vector<Box> dstBoxes)
    : comm_(comm), src_(std::move(srcBoxes)), dst_(std::move(dstBoxes)) {
    MPI_Comm_rank(comm_, &rank_);
    MPI_Comm_size(comm_, &size_);
    scount_.resize(size_);
    sdispl_.resize(size_);
    rcount_.resize(size_);
    rdispl_.resize(size_);
}

void Redistribution::exchange(const double* in, const Box& inBox, const std::vector<Box>& inBoxes,
                              double* out, const Box& outBox, const std::vector<Box>& outBoxes) {
    // Sizes: what I send to q = my input box ∩ q's output box; what I get from q
    // = q's input box ∩ my output box. Both sides compute the same intersections.
    long ns = 0, nr = 0;
    for (int q = 0; q < size_; ++q) {
        scount_[q] = int(intersect(inBox, outBoxes[q]).size());
        rcount_[q] = int(intersect(inBoxes[q], outBox).size());
        sdispl_[q] = int(ns);
        rdispl_[q] = int(nr);
        ns += scount_[q];
        nr += rcount_[q];
    }
    sendBuf_.resize(ns);
    recvBuf_.resize(nr);

    for (int q = 0; q < size_; ++q) {
        double* b = sendBuf_.data() + sdispl_[q];
        forBox(intersect(inBox, outBoxes[q]), inBox, [&](long o) { *b++ = in[o]; });
        if (q != rank_) stats.alltoallBytes += long(scount_[q]) * long(sizeof(double));
    }
    MPI_Alltoallv(sendBuf_.data(), scount_.data(), sdispl_.data(), MPI_DOUBLE,
                  recvBuf_.data(), rcount_.data(), rdispl_.data(), MPI_DOUBLE, comm_);
    stats.alltoalls++;
    for (int q = 0; q < size_; ++q) {
        const double* b = recvBuf_.data() + rdispl_[q];
        forBox(intersect(inBoxes[q], outBox), outBox, [&](long o) { out[o] = *b++; });
    }
}

void Redistribution::run(const double* src, double* dst) {
    exchange(src, src_[rank_], src_, dst, dst_[rank_], dst_);
}

void Redistribution::runBack(const double* dst, double* src) {
    exchange(dst, dst_[rank_], dst_, src, src_[rank_], src_);
}

}  // namespace core
