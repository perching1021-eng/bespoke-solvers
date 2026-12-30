// drv NX NY PX PY MODE OUT: 40 pressure solves of a rough problem. MODE solve: write the raw bits of x, in global order. MODE other: only
// the halo exchanges and reductions of the same number of iterations (read from OUT.its), so that the difference in messages is the all-to-alls.
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <string>
#include "flow/pressure.hpp"
using namespace cf2d;
int main(int c, char** v) {
  MPI_Init(&c, &v);
  {
    const int nx = atoi(v[1]), ny = atoi(v[2]);
    grid::Block b(MPI_COMM_WORLD, nx, ny, atoi(v[3]), atoi(v[4]));
    const std::string mode = v[5], out = v[6];
    flow::Pressure s(b, 0.02 / nx, 0.02 / ny);
    grid::Field rx(b.size()), ry(b.size()), f(b.size()), x(b.size());
    auto vol = [&](int i, int j) { return 1 + 6 / (1 + std::exp(4 * std::sin(0.5 * i) + std::cos(0.8 * j))); };
    std::vector<double> all(size_t(nx) * ny * 40);
    long its = 0;
    if (mode == "solve") {
      for (int n = 0; n < 40; ++n) {
        for (int j = 0; j <= b.ny; ++j) for (int i = 0; i <= b.nx; ++i) {
          const int k = b.at(i, j), gi = b.x0 + i, gj = b.y0 + j;
          rx[k] = vol(2 * gi + n, 2 * gj + 1); ry[k] = vol(2 * gi + 1 + n, 2 * gj); f[k] = std::sin(12.9898 * gi + 78.233 * gj + n) * 43.7;
        }
        its += s.solve(rx.data(), ry.data(), f, x, 1e-9);
        for (int j = 0; j < b.ny; ++j) for (int i = 0; i < b.nx; ++i) all[(size_t(n) * ny + b.y0 + j) * nx + b.x0 + i] = x[b.at(i, j)];
      }
      MPI_Allreduce(MPI_IN_PLACE, all.data(), int(all.size()), MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);   // the other ranks hold 0
      if (b.rank == 0) {
        FILE* o = fopen((out + ".bin").c_str(), "wb"); fwrite(all.data(), 8, all.size(), o); fclose(o);
        o = fopen((out + ".its").c_str(), "w"); fprintf(o, "%ld\n", its); fclose(o);
      }
    } else {
      FILE* o = fopen((out + ".its").c_str(), "r"); if (!o || fscanf(o, "%ld", &its) != 1) MPI_Abort(MPI_COMM_WORLD, 1); fclose(o);
      double d = 0;
      for (long k = 0; k < 3 * its + 40; ++k) MPI_Allreduce(MPI_IN_PLACE, &d, 1, MPI_DOUBLE, MPI_SUM, b.comm);
      for (long k = 0; k < its + 40; ++k) { b.exchange_y(x.data(), 1); b.exchange_x(x.data(), 1); }
      MPI_Allreduce(MPI_IN_PLACE, all.data(), int(all.size()), MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
    }
  }
  MPI_Finalize();
}
