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

GridCost mgGridCost(int Nx, int Ny, int Nz, int px, int pz, const MgHaloPlan& h, const GridModel& m) {
    const double sx = double(Nx) / px, sy = Ny, sz = double(Nz) / pz;
    const double nbrX = px > 1 ? 2.0 : 0.0, nbrZ = pz > 1 ? 2.0 : 0.0;   // periodic in x and z
    // Explicit terms: x faces (y and z extent, y ghosts on planes with edges), then z planes with the x and y ghosts.
    const double bytesX = 8.0 * nbrX * (m.edgePlanes * (sy + 2) * sz + m.facePlanes * sy * sz);
    const double bytesZ = 8.0 * nbrZ * (m.edgePlanes * (sx + 2) * (sy + 2) + m.facePlanes * sx * sy);
    // Multigrid: one scalar plane per exchange, x faces Ny nz and z faces Ny (nx + 2) on the finest level, x 4/3 over the levels.
    const double mgBytes = 8.0 * h.exchanges * 4.0 / 3.0 * (nbrX * sy * sz + nbrZ * (sx + 2) * sy);
    GridCost c;
    c.px = px;
    c.py = 1;
    c.pz = pz;
    c.latency = m.alpha * (m.exchanges + h.exchanges * h.levels) * (nbrX + nbrZ);
    c.bandwidth = m.beta * (bytesX + bytesZ + mgBytes);
    return c;
}

std::vector<GridCost> rankMgGrids(int np, int Nx, int Ny, int Nz, const MgHaloPlan& h, const GridModel& m) {
    std::vector<GridCost> out;
    for (int px = 1; px <= np; ++px)
        if (np % px == 0 && Nx % px == 0 && Nz % (np / px) == 0) out.push_back(mgGridCost(Nx, Ny, Nz, px, np / px, h, m));
    std::stable_sort(out.begin(), out.end(), [](const GridCost& a, const GridCost& b) { return a.total() < b.total(); });
    return out;
}

double mgComputeSeconds(int Nx, int Ny, int Nz, int px, int pz, double span, const MgComputeModel& c) {
    const double n = double(Nx) * Ny * Nz / (double(px) * pz);
    const double nx = double(Nx) / px;
    return c.cellSeconds * n * ((1.0 - c.mgFraction) + c.mgFraction * span) * (1.0 + c.rowCells / nx);
}

size_t pickMgGrid(const std::vector<GridCost>& ranked, const std::vector<double>& spans, int Nx, int Ny, int Nz,
                  const MgComputeModel& c) {
    size_t pick = ranked.size();
    double best = 0;
    for (size_t q = 0; q < ranked.size() && q < spans.size(); ++q) {
        if (spans[q] <= 0) continue;
        const double t = mgComputeSeconds(Nx, Ny, Nz, ranked[q].px, ranked[q].pz, spans[q], c) + ranked[q].total();
        if (pick == ranked.size() || t < best) {
            pick = q;
            best = t;
        }
    }
    return pick;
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
