#include "grid/block.hpp"

#include <cstdio>
#include <cstdlib>

namespace cf2d::grid {

void fatal(const char* what) {
  std::fprintf(stderr, "counterflow2d: %s\n", what);
  MPI_Abort(MPI_COMM_WORLD, 1);
  std::abort();
}

Block::Block(MPI_Comm c, int global_nx, int global_ny, int px_in, int py_in) : gnx(global_nx), gny(global_ny), px(px_in), py(py_in), comm(c) {
  MPI_Comm_rank(comm, &rank);
  MPI_Comm_size(comm, &ranks);
  if (px == 0 || py == 0) {
    double best = 1e300;
    for (int a = 1; a <= ranks; ++a) {
      if (ranks % a) continue;
      const double halo = double(gnx) / a + double(gny) / (ranks / a);
      if (halo < best) { best = halo; px = a; py = ranks / a; }
    }
  }
  if (px * py != ranks) fatal("px * py is not the number of ranks");
  if (gnx < 2 * px || gny < 2 * py) fatal("fewer than two cells per rank in one direction");
  const int a = rank % px, b = rank / px;
  auto first = [](int n, int parts, int k) { return static_cast<int>(static_cast<long>(n) * k / parts); };
  x0 = first(gnx, px, a);
  y0 = first(gny, py, b);
  nx = first(gnx, px, a + 1) - x0;
  ny = first(gny, py, b + 1) - y0;
  west = a == 0; east = a == px - 1; south = b == 0; north = b == py - 1;
  nb_west_ = west ? MPI_PROC_NULL : rank - 1;
  nb_east_ = east ? MPI_PROC_NULL : rank + 1;
  nb_south_ = south ? MPI_PROC_NULL : rank - px;
  nb_north_ = north ? MPI_PROC_NULL : rank + px;
}

template <class Real>
void Block::exchange_y(Real* f, int m) {
  if (py == 1) return;
  const size_t n = nx + 2;
  Real *s0 = buffer<Real>(4 * m * n), *s1 = s0 + m * n, *r0 = s1 + m * n, *r1 = r0 + m * n;
  const MPI_Datatype type = sizeof(Real) == 4 ? MPI_FLOAT : MPI_DOUBLE;
  for (int c = 0; c < m; ++c) {
    const Real* g = f + size_t(c) * size();
    for (size_t i = 0; i < n; ++i) { s0[c * n + i] = g[at(-1, 0) + i]; s1[c * n + i] = g[at(-1, ny - 1) + i]; }
  }
  const int count = static_cast<int>(m * n);
  MPI_Sendrecv(s0, count, type, nb_south_, 0, r1, count, type, nb_north_, 0, comm, MPI_STATUS_IGNORE);
  MPI_Sendrecv(s1, count, type, nb_north_, 1, r0, count, type, nb_south_, 1, comm, MPI_STATUS_IGNORE);
  for (int c = 0; c < m; ++c) {
    Real* g = f + size_t(c) * size();
    if (!south) for (size_t i = 0; i < n; ++i) g[at(-1, -1) + i] = r0[c * n + i];
    if (!north) for (size_t i = 0; i < n; ++i) g[at(-1, ny) + i] = r1[c * n + i];
  }
}

template <class Real>
void Block::exchange_x(Real* f, int m) {
  if (px == 1) return;
  const size_t n = ny + 3;
  Real *s0 = buffer<Real>(4 * m * n), *s1 = s0 + m * n, *r0 = s1 + m * n, *r1 = r0 + m * n;
  const MPI_Datatype type = sizeof(Real) == 4 ? MPI_FLOAT : MPI_DOUBLE;
  for (int c = 0; c < m; ++c) {
    const Real* g = f + size_t(c) * size();
    for (size_t j = 0; j < n; ++j) { s0[c * n + j] = g[j * row() + 1]; s1[c * n + j] = g[j * row() + nx]; }
  }
  const int count = static_cast<int>(m * n);
  MPI_Sendrecv(s0, count, type, nb_west_, 2, r1, count, type, nb_east_, 2, comm, MPI_STATUS_IGNORE);
  MPI_Sendrecv(s1, count, type, nb_east_, 3, r0, count, type, nb_west_, 3, comm, MPI_STATUS_IGNORE);
  for (int c = 0; c < m; ++c) {
    Real* g = f + size_t(c) * size();
    if (!west) for (size_t j = 0; j < n; ++j) g[j * row()] = r0[c * n + j];
    if (!east) for (size_t j = 0; j < n; ++j) g[j * row() + nx + 1] = r1[c * n + j];
  }
}

template void Block::exchange_y(double*, int);
template void Block::exchange_x(double*, int);
template void Block::exchange_y(float*, int);
template void Block::exchange_x(float*, int);

}  // namespace cf2d::grid
