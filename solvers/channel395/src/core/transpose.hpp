// Redistributing a 3D array between two decompositions ("transposes").
//
// A Box is a block of the global index space: lower corner lo and size n.
// Data for a box is stored contiguously, x fastest, without ghosts.
// redistribute() moves data within a sub-communicator from one set of boxes
// (each rank's source box) to another (each rank's destination box), with one
// MPI_Alltoallv. Each rank sends to rank q the part of its source box that
// lies inside q's destination box. Works for any pair of layouts that cover
// the same region; the pressure solver uses it for pencil transposes.
#pragma once
#include <mpi.h>
#include <array>
#include <vector>

namespace core {

struct Box {
    std::array<int, 3> lo{}, n{};
    long size() const { return long(n[0]) * n[1] * n[2]; }
};

Box intersect(const Box& a, const Box& b);   // empty box (some n = 0) if disjoint

// Precomputed plan for one direction of a transpose (src layout -> dst layout).
class Redistribution {
public:
    // comm: the sub-communicator; srcBoxes[q] / dstBoxes[q]: the boxes of rank q in comm.
    Redistribution(MPI_Comm comm, std::vector<Box> srcBoxes, std::vector<Box> dstBoxes);
    void run(const double* src, double* dst);           // src in my src box -> dst in my dst box
    void runBack(const double* dst, double* src);       // the inverse
private:
    void exchange(const double* in, const Box& inBox, const std::vector<Box>& inBoxes,
                  double* out, const Box& outBox, const std::vector<Box>& outBoxes);
    MPI_Comm comm_;
    int rank_, size_;
    std::vector<Box> src_, dst_;
    std::vector<double> sendBuf_, recvBuf_;
    std::vector<int> scount_, sdispl_, rcount_, rdispl_;
};

}  // namespace core
