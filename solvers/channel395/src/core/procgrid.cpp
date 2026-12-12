#include "procgrid.hpp"
#include <algorithm>

namespace core {

GridCost gridCost(int Nx, int Ny, int Nz, int py, int pz, const GridModel& m) {
    const double sx = Nx, sy = double(Ny) / py, sz = double(Nz) / pz;
    const double n = sx * sy * sz;
    // Neighbours per rank, averaged over the block positions: walls in y, periodic in z (x is whole: always self).
    const double nbrY = 2.0 * (py - 1) / py;
    const double nbrZ = pz > 1 ? 2.0 : 0.0;
    // One-cell-deep planes on the faces that cross ranks; planes with edges carry the two ghost layers of the other directions.
    const double bytesY = 8.0 * nbrY * (m.edgePlanes * (sx + 2) * sz + m.facePlanes * sx * sz);
    const double bytesZ = 8.0 * nbrZ * (m.edgePlanes * (sx + 2) * (sy + 2) + m.facePlanes * sx * sy);
    const double msgs = m.exchanges * (nbrY + nbrZ);
    const double half = 0.5 * m.alltoallsPerStep;   // calls on each sub-communicator
    const double partners = half * (pz - 1) + half * (py - 1);
    const double a2aBytes = half * 8.0 * n * ((pz - 1.0) / pz + (py - 1.0) / py);
    GridCost c;
    c.py = py;
    c.pz = pz;
    c.latency = m.alpha * (msgs + partners);
    c.bandwidth = m.beta * (bytesY + bytesZ + a2aBytes);
    return c;
}

bool gridValid(int Nx, int Ny, int Nz, int py, int pz) {
    return py >= 1 && pz >= 1 && py <= std::min(Ny, Nz) && pz <= std::min(Nx, Nz);
}

std::vector<GridCost> rankGrids(int np, int Nx, int Ny, int Nz, const GridModel& m) {
    std::vector<GridCost> out;
    for (int py = 1; py <= np; ++py)
        if (np % py == 0 && gridValid(Nx, Ny, Nz, py, np / py)) out.push_back(gridCost(Nx, Ny, Nz, py, np / py, m));
    std::stable_sort(out.begin(), out.end(), [](const GridCost& a, const GridCost& b) { return a.total() < b.total(); });
    return out;
}

}  // namespace core
