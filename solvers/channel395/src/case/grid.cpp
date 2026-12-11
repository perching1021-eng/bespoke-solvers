#include "grid.hpp"
#include <cstdio>
#include <fstream>
#include <sstream>

namespace chan {

// Derived per-axis geometry, with OpenFOAM's formulas (notes/07 §2):
//   weight  w = dN / (dO + dN)   (surfaceInterpolation::makeWeights),
//   delta     = 1 / |C_N - C_P|  (internal faces), 1 / (dO + dN) across a cyclic face,
//               1 / |C_f - C_P| at a wall (fvPatch::delta: normal distance).
// dO = face - owner centre, dN = neighbour centre - face.
static void finishAxis(Axis& a) {
    const int N = a.N;
    a.length = a.node[N] - a.node[0];
    a.centre.resize(N);
    a.width.resize(N);
    for (int c = 0; c < N; ++c) {
        a.centre[c] = 0.5 * (a.node[c] + a.node[c + 1]);
        a.width[c] = a.node[c + 1] - a.node[c];
    }
    a.w.assign(N + 1, 1.0);
    a.delta.assign(N + 1, 0.0);
    for (int f = 1; f < N; ++f) {
        const double dO = a.node[f] - a.centre[f - 1];
        const double dN = a.centre[f] - a.node[f];
        a.w[f] = dN / (dO + dN);
        a.delta[f] = 1.0 / (a.centre[f] - a.centre[f - 1]);
    }
    if (a.periodic) {   // face 0 == face N: owner = last cell, neighbour = first cell
        const double dO = a.node[N] - a.centre[N - 1];
        const double dN = a.centre[0] - a.node[0];
        a.w[0] = a.w[N] = dN / (dO + dN);
        a.delta[0] = a.delta[N] = 1.0 / (dO + dN);
    } else {            // walls
        a.delta[0] = 1.0 / (a.centre[0] - a.node[0]);
        a.delta[N] = 1.0 / (a.node[N] - a.centre[N - 1]);
    }
}

Grid readGrid(const std::string& path, MPI_Comm comm) {
    Grid g;
    int rank;
    MPI_Comm_rank(comm, &rank);
    const char names[3] = {'x', 'y', 'z'};
    int N[3] = {0, 0, 0};
    std::vector<double> nodes[3];

    if (rank == 0) {
        std::ifstream in(path);
        if (!in) {
            std::fprintf(stderr, "readGrid: cannot open %s\n", path.c_str());
            MPI_Abort(comm, 1);
        }
        std::stringstream body;   // file without comment lines
        for (std::string line; std::getline(in, line);)
            if (!line.empty() && line[0] != '#') body << line << '\n';
        for (int a = 0; a < 3; ++a) {
            char name;
            body >> name >> N[a];
            if (!body || name != names[a]) {
                std::fprintf(stderr, "readGrid: expected '%c <cells>' in %s\n", names[a], path.c_str());
                MPI_Abort(comm, 1);
            }
            nodes[a].resize(N[a] + 1);
            for (double& x : nodes[a]) body >> x;
            if (!body) {
                std::fprintf(stderr, "readGrid: short node list for %c in %s\n", names[a], path.c_str());
                MPI_Abort(comm, 1);
            }
        }
    }
    MPI_Bcast(N, 3, MPI_INT, 0, comm);
    const bool periodic[3] = {true, false, true};   // channel: x, z periodic; walls in y
    for (int a = 0; a < 3; ++a) {
        nodes[a].resize(N[a] + 1);
        MPI_Bcast(nodes[a].data(), N[a] + 1, MPI_DOUBLE, 0, comm);
        Axis& ax = g.ax[a];
        ax.N = N[a];
        ax.periodic = periodic[a];
        ax.node = nodes[a];
        finishAxis(ax);
    }
    return g;
}

Grid readGrid(const std::string& path, const core::Decomp& d) {
    Grid g = readGrid(path, d.comm);
    for (int a = 0; a < 3; ++a)
        if (g.ax[a].N != d.gn[a]) {
            if (d.rank == 0)
                std::fprintf(stderr, "readGrid: %s has %d cells in direction %d, decomposition expects %d\n",
                             path.c_str(), g.ax[a].N, a, d.gn[a]);
            MPI_Abort(d.comm, 1);
        }
    return g;
}

}  // namespace chan
