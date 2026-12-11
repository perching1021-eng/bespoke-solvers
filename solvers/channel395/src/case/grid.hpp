// The channel395 mesh: a tensor product of three 1-D axes (spec: notes/07 §2).
//
// Every cell is a box, so all geometry reduces to per-axis arrays, indexed by
// GLOBAL cell or face number:
//   cell c (0..N-1) spans node[c]..node[c+1];
//   face f (0..N)   is the plane at node[f], between cell f-1 (owner) and cell f.
// On a periodic axis, face 0 and face N are the same (cyclic) face; on a wall
// axis they are the two walls.
// Each rank stores the full 1-D arrays (40 + 50 + 30 numbers here; even a
// billion-cell mesh has only a few thousand per axis).
#pragma once
#include <string>
#include <vector>
#include "../core/decomp.hpp"

namespace chan {

struct Axis {
    int N = 0;                    // cells
    bool periodic = false;
    double length = 0;
    std::vector<double> node;     // N+1 node coordinates, as read from the grid file
    std::vector<double> centre;   // N cell centres
    std::vector<double> width;    // N cell widths
    // Per face f = 0..N (notes/07 §2):
    std::vector<double> w;        // linear-interpolation weight of the owner (cell f-1);
                                  //   wall faces: 1 (not used)
    std::vector<double> delta;    // deltaCoeff: 1 / (distance between the two centres);
                                  //   wall faces: 1 / (distance from the centre to the wall)

    // Global cell index of local index i on a rank whose box starts at off;
    // wraps around on a periodic axis (ghost cells -1 and n map to the far side).
    int cell(int off, int i) const {
        int c = off + i;
        if (periodic) c = (c + N) % N;
        return c;
    }
};

struct Grid {
    Axis ax[3];   // 0 = x (periodic), 1 = y (walls), 2 = z (periodic)

    // Cell volume and face areas from global indices.
    double V(int gi, int gj, int gk) const {
        return ax[0].width[gi] * ax[1].width[gj] * ax[2].width[gk];
    }
};

// Read the grid file (format: tools/make_grid.py). Rank 0 reads it and
// broadcasts, so 100k ranks do not all open the same file.
Grid readGrid(const std::string& path, MPI_Comm comm);
// Same, and abort unless the sizes match the decomposition.
Grid readGrid(const std::string& path, const core::Decomp& d);
// Global cell counts, for building the decomposition.
inline std::array<int, 3> sizes(const Grid& g) { return {g.ax[0].N, g.ax[1].N, g.ax[2].N}; }

}  // namespace chan
