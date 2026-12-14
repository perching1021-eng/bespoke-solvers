#include "comm.hpp"
#include <vector>

namespace core {

CommStats stats;

// Visit every cell of the plane "index p in direction dir" (p may be a ghost
// index, -1 or n[dir]) in a fixed order, calling f(i, j, k). In the other two
// directions the range is [lo, hi). Sender and receiver use the same order.
template <class F>
static void forPlane(int dir, int p, const int lo[3], const int hi[3], F f) {
    if (dir == 0) {
        for (int k = lo[2]; k < hi[2]; ++k)
            for (int j = lo[1]; j < hi[1]; ++j) f(p, j, k);
    } else if (dir == 1) {
        for (int k = lo[2]; k < hi[2]; ++k)
            for (int i = lo[0]; i < hi[0]; ++i) f(i, p, k);
    } else {
        for (int j = lo[1]; j < hi[1]; ++j)
            for (int i = lo[0]; i < hi[0]; ++i) f(i, j, p);
    }
}

// Exchange the ghost planes of the given directions (dirs[0..nd-1]) at once.
// lo/hi: plane ranges in the other directions.
static void exchangeDirs(const std::vector<Field*>& f, const Decomp& d, const int* dirs, int nd,
                         const int lo[3], const int hi[3]) {
    long planeSize[3];
    for (int dir = 0; dir < 3; ++dir) {
        planeSize[dir] = 1;
        for (int o = 0; o < 3; ++o)
            if (o != dir) planeSize[dir] *= (hi[o] - lo[o]);
    }
    std::vector<double> sbuf[3][2], rbuf[3][2];
    MPI_Request req[12];
    int nreq = 0;

    // Message tag = 2*dir + (side of the RECEIVER's ghost layer it fills).
    // A rank's low plane goes to its low neighbour, where it fills the HIGH
    // ghost layer; so it is sent with tag 2*dir+1. This also works when a rank
    // is its own neighbour (one rank across a periodic direction).
    for (int a = 0; a < nd; ++a)
        for (int side = 0; side < 2; ++side) {
            const int dir = dirs[a];
            if (d.nbr[dir][side] == MPI_PROC_NULL) continue;  // wall: nothing to receive
            rbuf[dir][side].resize(size_t(planeSize[dir]) * f.size());
            MPI_Irecv(rbuf[dir][side].data(), int(rbuf[dir][side].size()), MPI_DOUBLE,
                      d.nbr[dir][side], 2 * dir + side, d.comm, &req[nreq++]);
        }
    for (int a = 0; a < nd; ++a)
        for (int side = 0; side < 2; ++side) {
            const int dir = dirs[a];
            if (d.nbr[dir][side] == MPI_PROC_NULL) continue;
            auto& b = sbuf[dir][side];
            b.reserve(size_t(planeSize[dir]) * f.size());
            const int p = (side == 0) ? 0 : d.n[dir] - 1;  // interior plane next to that side
            for (const Field* fld : f)
                forPlane(dir, p, lo, hi, [&](int i, int j, int k) { b.push_back((*fld)(i, j, k)); });
            MPI_Isend(b.data(), int(b.size()), MPI_DOUBLE, d.nbr[dir][side],
                      2 * dir + (1 - side), d.comm, &req[nreq++]);
            stats.haloMsgs++;
            stats.haloBytes += long(b.size() * sizeof(double));
        }
    MPI_Waitall(nreq, req, MPI_STATUSES_IGNORE);
    for (int a = 0; a < nd; ++a)
        for (int side = 0; side < 2; ++side) {
            const int dir = dirs[a];
            if (d.nbr[dir][side] == MPI_PROC_NULL) continue;
            const double* b = rbuf[dir][side].data();
            const int g = (side == 0) ? -1 : d.n[dir];      // ghost plane on that side
            for (Field* fld : f)
                forPlane(dir, g, lo, hi, [&](int i, int j, int k) { (*fld)(i, j, k) = *b++; });
        }
}

void exchange(std::initializer_list<Field*> fl, const Decomp& d) {
    const std::vector<Field*> f(fl);
    const int lo[3] = {0, 0, 0}, hi[3] = {d.n[0], d.n[1], d.n[2]};
    const int dirs[3] = {0, 1, 2};
    exchangeDirs(f, d, dirs, 3, lo, hi);   // all 6 face planes at once
    stats.haloCalls++;
}

// Direction by direction; each later direction also carries the ghosts filled
// by the earlier ones, so edges and corners arrive correctly (a value two hops
// away travels in two steps).
void exchangeAll(std::initializer_list<Field*> fl, const Decomp& d) {
    const std::vector<Field*> f(fl);
    int lo[3] = {0, 0, 0}, hi[3] = {d.n[0], d.n[1], d.n[2]};
    for (int dir = 0; dir < 3; ++dir) {
        exchangeDirs(f, d, &dir, 1, lo, hi);
        lo[dir] = -1;            // from now on include this direction's ghosts
        hi[dir] = d.n[dir] + 1;
    }
    stats.haloCalls++;
}

double gSum(double x, const Decomp& d) {
    double r;
    MPI_Allreduce(&x, &r, 1, MPI_DOUBLE, MPI_SUM, d.comm);
    stats.allreduces++;
    return r;
}

double gMax(double x, const Decomp& d) {
    double r;
    MPI_Allreduce(&x, &r, 1, MPI_DOUBLE, MPI_MAX, d.comm);
    stats.allreduces++;
    return r;
}

void gSumN(double* x, int m, const Decomp& d) {
    MPI_Allreduce(MPI_IN_PLACE, x, m, MPI_DOUBLE, MPI_SUM, d.comm);
    stats.allreduces++;
}

void gMaxN(double* x, int m, const Decomp& d) {
    MPI_Allreduce(MPI_IN_PLACE, x, m, MPI_DOUBLE, MPI_MAX, d.comm);
    stats.allreduces++;
}

}  // namespace core
