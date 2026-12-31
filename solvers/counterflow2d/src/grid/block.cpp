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
void Block::swap(Real* f, int m, std::initializer_list<Side> sides, const std::function<void(int)>& meanwhile) {
  const MPI_Datatype type = sizeof(Real) == 4 ? MPI_FLOAT : MPI_DOUBLE;
  size_t room = 0;
  bool alone = true;
  for (const Side& s : sides) { room += 2 * size_t(m) * s.count; alone = alone && s.peer == MPI_PROC_NULL; }
  if (alone) {
    if (meanwhile) for (int c = 0; c < m; ++c) meanwhile(c);
    return;
  }
  Real* const start = buffer<Real>(room);
  MPI_Request req[8];
  int n = 0;
  Real* b = start;
  for (const Side& s : sides) {              // a message carries the side it left from; it arrives at the opposite one
    if (s.peer != MPI_PROC_NULL) MPI_Irecv(b, m * s.count, type, s.peer, s.tag ^ 1, comm, &req[n++]);
    b += size_t(m) * s.count;
  }
  for (const Side& s : sides) {
    if (s.peer != MPI_PROC_NULL) {
      for (int c = 0; c < m; ++c) {
        const Real* g = f + size_t(c) * size() + s.cell;
        for (int i = 0; i < s.count; ++i) b[c * s.count + i] = g[i * s.stride];
      }
      MPI_Isend(b, m * s.count, type, s.peer, s.tag, comm, &req[n++]);
    }
    b += size_t(m) * s.count;
  }
  if (meanwhile)
    for (int c = 0; c < m; ++c) {
      meanwhile(c);
      int done;                              // many MPI libraries move messages only inside a call
      MPI_Testall(n, req, &done, MPI_STATUSES_IGNORE);
    }
  MPI_Waitall(n, req, MPI_STATUSES_IGNORE);
  b = start;
  for (const Side& s : sides) {
    if (s.peer != MPI_PROC_NULL)
      for (int c = 0; c < m; ++c) {
        Real* g = f + size_t(c) * size() + s.ghost;
        for (int i = 0; i < s.count; ++i) g[i * s.stride] = b[c * s.count + i];
      }
    b += size_t(m) * s.count;
  }
}

template <class Real>
void Block::exchange(Real* f, int m, const std::function<void(int)>& meanwhile) {
  swap(f, m, {{nb_west_, 0, at(0, 0), at(-1, 0), row(), ny}, {nb_east_, 1, at(nx - 1, 0), at(nx, 0), row(), ny},
              {nb_south_, 2, at(0, 0), at(0, -1), 1, nx}, {nb_north_, 3, at(0, ny - 1), at(0, ny), 1, nx}}, meanwhile);
}

template <class Real>
void Block::exchange_y(Real* f, int m) {
  swap(f, m, {{nb_south_, 2, at(-1, 0), at(-1, -1), 1, nx + 2}, {nb_north_, 3, at(-1, ny - 1), at(-1, ny), 1, nx + 2}});
}

template <class Real>
void Block::exchange_x(Real* f, int m) {
  swap(f, m, {{nb_west_, 0, at(0, -1), at(-1, -1), row(), ny + 3}, {nb_east_, 1, at(nx - 1, -1), at(nx, -1), row(), ny + 3}});
}

template void Block::exchange(double*, int, const std::function<void(int)>&);
template void Block::exchange(float*, int, const std::function<void(int)>&);
template void Block::exchange_y(double*, int);
template void Block::exchange_x(double*, int);
template void Block::exchange_y(float*, int);
template void Block::exchange_x(float*, int);

}  // namespace cf2d::grid
