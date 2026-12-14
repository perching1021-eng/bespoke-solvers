#include "decomp.hpp"
#include <exception>
#include <cstdarg>
#include <cstdio>
#include <cstdlib>
#include <vector>

namespace core {

void abortAll(MPI_Comm comm, const char* fmt, ...) {
    char msg[1024];
    va_list ap;
    va_start(ap, fmt);
    std::vsnprintf(msg, sizeof msg, fmt, ap);
    va_end(ap);
    int r = 0;
    MPI_Comm_rank(MPI_COMM_WORLD, &r);
    std::fprintf(stderr, "[r%d FATAL] %s\n", r, msg);
    std::fflush(stderr);
    MPI_Abort(comm, 1);
    std::abort();
}

void blockSplit(int N, int P, int c, int& n, int& off) {
    int base = N / P, extra = N % P;
    n = base + (c < extra ? 1 : 0);
    off = c * base + (c < extra ? c : extra);
}

static std::array<int, 3> rowMajor(int r, std::array<int, 3> n) {
    return {r / (n[1] * n[2]), (r / n[2]) % n[1], r % n[2]};
}

long offNodeMessages(std::array<int, 3> dims, std::array<bool, 3> periodic, const int* nodeOfRank, long* total) {
    const int p = dims[0] * dims[1] * dims[2];
    long off = 0, all = 0;
    for (int r = 0; r < p; ++r) {
        const std::array<int, 3> c = rowMajor(r, dims);
        for (int k = 0; k < 3; ++k) {
            if (dims[k] == 1) continue;
            for (int s = -1; s <= 1; s += 2) {
                std::array<int, 3> q = c;
                q[k] += s;
                if (q[k] < 0 || q[k] >= dims[k]) {
                    if (!periodic[k]) continue;
                    q[k] = (q[k] + dims[k]) % dims[k];
                }
                ++all;
                if (nodeOfRank[(q[0] * dims[1] + q[1]) * dims[2] + q[2]] != nodeOfRank[r]) ++off;
            }
        }
    }
    if (total) *total = all;
    return off;
}

bool chooseNodeBlock(std::array<int, 3> dims, std::array<bool, 3> periodic, int nodeSize, std::array<int, 3>& block) {
    (void)periodic;   // the cost below holds either way (kept for callers that state the grid's periodicity)
    long best = -1;
    for (int b0 = 1; b0 <= dims[0]; ++b0) {
        if (dims[0] % b0 || nodeSize % b0) continue;
        for (int b1 = 1; b1 <= dims[1]; ++b1) {
            if (dims[1] % b1 || (nodeSize / b0) % b1) continue;
            const int b2 = nodeSize / (b0 * b1);
            if (b2 > dims[2] || dims[2] % b2) continue;
            const int b[3] = {b0, b1, b2};
            long cost = 0;   // off-node messages per node per exchange: 2 faces of nodeSize / b_k ranks per cut direction (a block
                             // spanning a whole direction cuts nothing: periodic neighbours wrap onto the node, walls have none)
            for (int k = 0; k < 3; ++k)
                if (b[k] < dims[k]) cost += 2L * nodeSize / b[k];
            if (best < 0 || cost < best) {
                best = cost;
                block = {b0, b1, b2};
            }
        }
    }
    return best >= 0;
}

int nodeBlockRank(std::array<int, 3> dims, std::array<int, 3> block, int node, int local) {
    const std::array<int, 3> nb = {dims[0] / block[0], dims[1] / block[1], dims[2] / block[2]};
    const std::array<int, 3> n = rowMajor(node, nb), l = rowMajor(local, block);
    int c[3];
    for (int k = 0; k < 3; ++k) c[k] = n[k] * block[k] + l[k];
    return (c[0] * dims[1] + c[1]) * dims[2] + c[2];
}

// A-038: this rank's node and its rank within it (real nodes or virtual ones), the node count and whether all nodes are the same size.
static bool findNode(MPI_Comm world, int nodeSize, int& node, int& local, int& size, int& nodes) {
    int wrank, wsize;
    MPI_Comm_rank(world, &wrank);
    MPI_Comm_size(world, &wsize);
    if (nodeSize > 0) {
        if (wsize % nodeSize) return false;
        node = wrank / nodeSize;
        local = wrank % nodeSize;
        size = nodeSize;
        nodes = wsize / nodeSize;
        return true;
    }
    MPI_Comm shm, leaders;
    MPI_Comm_split_type(world, MPI_COMM_TYPE_SHARED, wrank, MPI_INFO_NULL, &shm);
    MPI_Comm_rank(shm, &local);
    MPI_Comm_size(shm, &size);
    MPI_Comm_split(world, local == 0 ? 0 : MPI_UNDEFINED, wrank, &leaders);   // node ids in the order of their lowest world rank
    int nn[2] = {0, 0};
    if (local == 0) {
        MPI_Comm_rank(leaders, &nn[0]);
        MPI_Comm_size(leaders, &nn[1]);
        MPI_Comm_free(&leaders);
    }
    MPI_Bcast(nn, 2, MPI_INT, 0, shm);
    MPI_Comm_free(&shm);
    node = nn[0];
    nodes = nn[1];
    int mm[2] = {-size, size};
    MPI_Allreduce(MPI_IN_PLACE, mm, 2, MPI_INT, MPI_MAX, world);
    return -mm[0] == mm[1];   // every node holds the same number of ranks
}

Decomp makeDecomp(MPI_Comm world, std::array<int, 3> gn,
                  std::array<bool, 3> periodic, std::array<int, 3> dims_req, NodePlacement place) {
    Decomp d;
    int wsize, wrank;
    MPI_Comm_size(world, &wsize);
    MPI_Comm_rank(world, &wrank);

    int dims[3] = {dims_req[0], dims_req[1], dims_req[2]};
    MPI_Dims_create(wsize, 3, dims);
    int periods[3] = {periodic[0], periodic[1], periodic[2]};
    const std::array<int, 3> da = {dims[0], dims[1], dims[2]};
    MPI_Comm base = world;   // the communicator whose rank order becomes the Cartesian order (reorder = 0)
    if (place.blocks || place.nodeSize > 0) {   // A-038
        NodeInfo& ni = d.node;
        int node = 0, local = 0, size = 1, nodes = 1;
        const bool uniform = findNode(world, place.nodeSize, node, local, size, nodes);
        ni.measured = true;
        ni.nodeSize = size;
        ni.nodes = nodes;
        // The off-node counts are a diagnostic (rank 0's log line and metrics), so the node of every rank is gathered to world
        // rank 0 only: one int per rank there, nothing elsewhere (an all-gather would hold p ints on every rank: 4 MB each at 10^6).
        // MPI's default order: Cartesian rank = world rank.
        std::vector<int> nodeOf(wrank == 0 ? static_cast<size_t>(wsize) : 0);
        MPI_Gather(&node, 1, MPI_INT, nodeOf.data(), 1, MPI_INT, 0, world);
        if (wrank == 0) ni.offNodeDefault = offNodeMessages(da, periodic, nodeOf.data(), &ni.nbrMsgs);
        ni.offNode = ni.offNodeDefault;
        if (!place.blocks)
            ni.why = "run.node_blocks off";
        else if (!uniform)
            ni.why = "nodes hold different numbers of ranks";
        else if (!chooseNodeBlock(da, periodic, size, ni.block))
            ni.why = "no node block tiles the process grid";
        else {
            const int key = nodeBlockRank(da, ni.block, node, local);
            MPI_Comm_split(world, 0, key, &base);
            if (wrank == 0) {
                for (int n = 0; n < nodes; ++n)
                    for (int l = 0; l < size; ++l) nodeOf[size_t(nodeBlockRank(da, ni.block, n, l))] = n;
                ni.offNode = offNodeMessages(da, periodic, nodeOf.data());
            }
            ni.applied = true;
        }
    }
    // reorder = 0: keep the base's ranks (the world's, or A-038's node-block order), so rank numbers mean the same thing everywhere.
    MPI_Cart_create(base, 3, dims, periods, 0, &d.comm);
    if (base != world) MPI_Comm_free(&base);
    // A-056: freed with the last copy. Not while an exception unwinds (MPI_Comm_free is collective, and the other ranks are not
    // freeing: main's handler aborts every rank instead), and not after MPI_Finalize.
    d.commOwner = std::shared_ptr<MPI_Comm>(new MPI_Comm(d.comm), [](MPI_Comm* c) {
        int fin = 0;
        MPI_Finalized(&fin);
        if (!fin && std::uncaught_exceptions() == 0 && *c != MPI_COMM_NULL) MPI_Comm_free(c);
        delete c;
    });
    MPI_Comm_rank(d.comm, &d.rank);
    MPI_Comm_size(d.comm, &d.size);

    int coords[3];
    MPI_Cart_coords(d.comm, d.rank, 3, coords);
    for (int k = 0; k < 3; ++k) {
        d.dims[k] = dims[k];
        d.coords[k] = coords[k];
        d.gn[k] = gn[k];
        d.periodic[k] = periodic[k];
        blockSplit(gn[k], dims[k], coords[k], d.n[k], d.off[k]);
        MPI_Cart_shift(d.comm, k, 1, &d.nbr[k][0], &d.nbr[k][1]);
        if (gn[k] < dims[k]) {
            abortAll(world, "makeDecomp: %d ranks in direction %d but only %d cells", dims[k], k, gn[k]);
        }
    }
    return d;
}

}  // namespace core
