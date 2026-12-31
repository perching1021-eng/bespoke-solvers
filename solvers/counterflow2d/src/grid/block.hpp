// The 2-D mesh, cut into one rectangular block per rank, with a one-cell halo. Every field uses the same shape.
#pragma once
#include <mpi.h>

#include <functional>
#include <initializer_list>
#include <vector>

namespace cf2d::grid {

[[noreturn]] void fatal(const char* what);   // prints on this rank and aborts the job

using Field = std::vector<double>;           // one or more components, each Block::size() long, one after the other

// Cell (i, j), 0 <= i < nx, 0 <= j < ny. Faces share the index of the cell on their high side: u(i, j) is the west face, v(i, j) the south
// face. So u(nx, j) and v(i, ny) sit in the halo, except at the east and north boundaries of the domain, where they are values of this block.
class Block {
 public:
  Block(MPI_Comm comm, int global_nx, int global_ny, int px = 0, int py = 0);   // px * py ranks; 0: the grid with the shortest halos
  int nx, ny, x0, y0;                        // owned cells, and the global index of the first
  const int gnx, gny;
  int px, py;
  bool west, east, south, north;             // the block touches this boundary of the domain
  const MPI_Comm comm;
  int rank, ranks;

  int size() const { return (nx + 2) * (ny + 3); }   // one spare row for the ghost of v beyond the north boundary
  int at(int i, int j) const { return (j + 1) * (nx + 2) + i + 1; }
  int row() const { return nx + 2; }

  // Fill the halos of `components` consecutive fields from the neighbours. Collective over the neighbours. Real: double or float.
  // All four sides at once; the corner cells keep what they hold. If given, `meanwhile(c)` runs for each component c while the messages travel.
  // It may read f, but not the halo cells that the neighbours fill, and must not change what is sent: f in the cells next to another rank,
  // nor call an exchange itself: the buffer is shared.
  template <class Real>
  void exchange(Real* f, int components, const std::function<void(int)>& meanwhile = nullptr);
  // With corners: first y, then the caller's boundary ghosts in y, then x (whole columns, so that corners come along), then the caller's
  // boundary ghosts in x.
  template <class Real>
  void exchange_y(Real* f, int components);
  template <class Real>
  void exchange_x(Real* f, int components);

 private:
  struct Side { int peer, tag, cell, ghost, stride, count; };   // tag: west 0, east 1, south 2, north 3; first cell to send, first ghost to fill
  template <class Real>
  void swap(Real* f, int m, std::initializer_list<Side> sides, const std::function<void(int)>& meanwhile = nullptr);
  int nb_west_, nb_east_, nb_south_, nb_north_;
  template <class Real>
  Real* buffer(size_t n) {                   // room for n values to send and receive
    const size_t doubles = (n * sizeof(Real) + sizeof(double) - 1) / sizeof(double);
    if (buffer_.size() < doubles) buffer_.resize(doubles);
    return reinterpret_cast<Real*>(buffer_.data());
  }
  std::vector<double> buffer_;
};

}  // namespace cf2d::grid
