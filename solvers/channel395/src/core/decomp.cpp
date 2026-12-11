#include "decomp.hpp"
#include <cstdio>

namespace core {

void blockSplit(int N, int P, int c, int& n, int& off) {
    int base = N / P, extra = N % P;
    n = base + (c < extra ? 1 : 0);
    off = c * base + (c < extra ? c : extra);
}

Decomp makeDecomp(MPI_Comm world, std::array<int, 3> gn,
                  std::array<bool, 3> periodic, std::array<int, 3> dims_req) {
    Decomp d;
    int wsize;
    MPI_Comm_size(world, &wsize);

    int dims[3] = {dims_req[0], dims_req[1], dims_req[2]};
    MPI_Dims_create(wsize, 3, dims);
    int periods[3] = {periodic[0], periodic[1], periodic[2]};
    // reorder = 0: keep world ranks, so rank numbers in logs mean the same thing everywhere.
    MPI_Cart_create(world, 3, dims, periods, 0, &d.comm);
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
            if (d.rank == 0)
                std::fprintf(stderr, "makeDecomp: %d ranks in direction %d but only %d cells\n",
                             dims[k], k, gn[k]);
            MPI_Abort(world, 1);
        }
    }
    return d;
}

}  // namespace core
