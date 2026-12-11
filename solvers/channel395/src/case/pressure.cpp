#include "pressure.hpp"
#include <cmath>
#include <cstdio>

namespace chan {

// Axis::delta[f] = 1 / (distance between the centres on either side of face f)
// = 1/h_f for every interior face (grid.cpp).
void pressureCoeffsY(const Axis& y, std::vector<double>& a, std::vector<double>& b,
                     std::vector<double>& c) {
    const int N = y.N;
    a.assign(N, 0.0);
    b.assign(N, 0.0);
    c.assign(N, 0.0);
    for (int j = 0; j < N; ++j) {
        if (j > 0) a[j] = y.delta[j] / y.width[j];
        if (j < N - 1) c[j] = y.delta[j + 1] / y.width[j];
        b[j] = -(a[j] + c[j]);
    }
}

double uniformSpacing(const Axis& ax, const core::Decomp& d) {
    const double h = ax.length / ax.N;
    for (double w : ax.width)
        if (std::fabs(w - h) > 1e-12 * h) {
            if (d.rank == 0) std::fprintf(stderr, "uniformSpacing: axis is not uniform (%.17g vs %.17g)\n", w, h);
            MPI_Abort(d.comm, 1);
        }
    return h;
}

void applyPressureLaplacian(const core::Field& p, core::Field& out, const Grid& g,
                            const core::Decomp& d) {
    const Axis &X = g.ax[0], &Y = g.ax[1], &Z = g.ax[2];
    for (int k = 0; k < d.n[2]; ++k) {
        const int gk = d.off[2] + k;
        for (int j = 0; j < d.n[1]; ++j) {
            const int gj = d.off[1] + j;
            // y fluxes through the low and high faces of cell gj; zero at a wall
            const bool wallLo = (gj == 0), wallHi = (gj == Y.N - 1);
            for (int i = 0; i < d.n[0]; ++i) {
                const int gi = d.off[0] + i;
                const double P = p(i, j, k);
                double lx = ((p(i + 1, j, k) - P) * X.delta[gi + 1] - (P - p(i - 1, j, k)) * X.delta[gi]) / X.width[gi];
                double fyLo = wallLo ? 0.0 : (P - p(i, j - 1, k)) * Y.delta[gj];
                double fyHi = wallHi ? 0.0 : (p(i, j + 1, k) - P) * Y.delta[gj + 1];
                double ly = (fyHi - fyLo) / Y.width[gj];
                double lz = ((p(i, j, k + 1) - P) * Z.delta[gk + 1] - (P - p(i, j, k - 1)) * Z.delta[gk]) / Z.width[gk];
                out(i, j, k) = lx + ly + lz;
            }
        }
    }
}

}  // namespace chan
