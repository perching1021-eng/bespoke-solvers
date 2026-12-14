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
#include <memory>

namespace core {

// A-038: node-aware placement of the process grid. With blocks on, each node holds a compact b0 x b1 x b2 block of the grid: the
// block, among those that tile the grid, with the fewest off-node neighbour messages per exchange. Cartesian rank r keeps its
// row-major coordinates, so every rank's box, every neighbour relation and every reduction's order over comm are unchanged (results
// bitwise identical); only which process holds rank r changes. World rank 0 stays Cartesian rank 0. A node is the ranks sharing
// memory (MPI_COMM_TYPE_SHARED), or with nodeSize > 0 a virtual node of nodeSize consecutive world ranks (to exercise the mapping
// on one machine). Node sizes come from the run, never from the code (CLAUDE.md rule 10).
struct NodePlacement {
    bool blocks = false;   // run.node_blocks
    int nodeSize = 0;      // run.node_size: 0 = the real nodes; N > 0 = virtual nodes of N consecutive world ranks
};
struct NodeInfo {          // what makeDecomp found and did (set when blocks or nodeSize was requested)
    bool measured = false, applied = false;
    const char* why = "";            // why blocks were not applied (empty if they were or were not asked for)
    int nodeSize = 1, nodes = 1;
    std::array<int, 3> block{1, 1, 1};
    // The counts below are set on world rank 0 only (a diagnostic; the nodes are gathered there, not to every rank); 0 elsewhere.
    long nbrMsgs = 0;                // neighbour messages per exchange over all ranks (2 per direction with more than one rank)
    long offNode = 0, offNodeDefault = 0;   // of those, between nodes: this placement; MPI's default order (Cartesian rank = world rank)
};

// Off-node neighbour messages per exchange over all ranks of a dims grid, given the node of each Cartesian rank (row-major
// coordinates): each rank sends 2 per direction with dims > 1 (wrapping where periodic, none across a non-periodic boundary).
long offNodeMessages(std::array<int, 3> dims, std::array<bool, 3> periodic, const int* nodeOfRank, long* total = nullptr);
// The node block with the fewest off-node messages per exchange that tiles dims (b_k divides dims_k, product nodeSize); a block
// spanning a whole direction sends nothing off-node across it (one node holding the whole grid: the default order). false: none tiles.
bool chooseNodeBlock(std::array<int, 3> dims, std::array<bool, 3> periodic, int nodeSize, std::array<int, 3>& block);
// The Cartesian rank of local rank l on node n with that block (nodes tile the grid row-major, local ranks the block row-major).
int nodeBlockRank(std::array<int, 3> dims, std::array<int, 3> block, int node, int local);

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
    NodeInfo node;                   // A-038
    // A-056: owns comm. Copies of a Decomp share it, and the last one to go frees it (MPI_Comm_free; skipped after MPI_Finalize).
    // Anything that keeps comm (or a reference to the Decomp) must not outlive every copy.
    std::shared_ptr<MPI_Comm> commOwner;
};

// Split N cells over P parts as evenly as possible (the first N % P parts get one
// extra): part c gets n cells starting at off. Used by every layout in the solver.
void blockSplit(int N, int P, int c, int& n, int& off);

// Build the decomposition. dims_req: 0 entries are chosen by MPI_Dims_create.
// Aborts if some rank would get no cells in a direction.
Decomp makeDecomp(MPI_Comm world, std::array<int, 3> gn,
                  std::array<bool, 3> periodic, std::array<int, 3> dims_req = {0, 0, 0}, NodePlacement place = {});

// A-066 (F1): stop every rank of comm with a message. Each rank that calls it prints "[r<world rank> FATAL] <message>" to stderr and
// flushes before MPI_Abort, so the first rank to abort has always written why (printing on rank 0 only lost the message when another
// rank's MPI_Abort killed rank 0 first, as under MPICH). Same format as Env's fatal().
[[noreturn]] void abortAll(MPI_Comm comm, const char* fmt, ...) __attribute__((format(printf, 2, 3)));

}  // namespace core
