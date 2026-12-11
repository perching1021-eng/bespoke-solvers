// Domain decomposition on a 3D Cartesian process grid.
//
// The global mesh has gn[0] x gn[1] x gn[2] cells. The ranks form a
// dims[0] x dims[1] x dims[2] grid (MPI_Cart_create), and each rank owns one
// box of n[0] x n[1] x n[2] cells starting at global index off[].
// Directions marked periodic wrap around (channel: x and z); the others end at
// physical boundaries (channel: walls in y), where the neighbour is MPI_PROC_NULL.
#pragma once
#include <mpi.h>
#include <array>

namespace core {

struct Decomp {
    MPI_Comm comm = MPI_COMM_NULL;   // Cartesian communicator; use this, not MPI_COMM_WORLD
    int rank = 0, size = 1;
    std::array<int, 3> dims{}, coords{};
    std::array<int, 3> gn{};         // global cells per direction
    std::array<int, 3> n{};          // local cells per direction
    std::array<int, 3> off{};        // global index of this rank's first cell
    std::array<bool, 3> periodic{};
    int nbr[3][2];                   // neighbour rank: [dir][0] = low side, [dir][1] = high side

    // True if this rank's low (side=0) or high (side=1) face in direction d is a
    // physical boundary of the domain (a wall), not a processor or periodic face.
    bool atBoundary(int d, int side) const { return nbr[d][side] == MPI_PROC_NULL; }
    long nLocal() const { return long(n[0]) * n[1] * n[2]; }
};

// Split N cells over P parts as evenly as possible (the first N % P parts get one
// extra): part c gets n cells starting at off. Used by every layout in the solver.
void blockSplit(int N, int P, int c, int& n, int& off);

// Build the decomposition. dims_req: 0 entries are chosen by MPI_Dims_create.
// Aborts if some rank would get no cells in a direction.
Decomp makeDecomp(MPI_Comm world, std::array<int, 3> gn,
                  std::array<bool, 3> periodic, std::array<int, 3> dims_req = {0, 0, 0});

}  // namespace core
