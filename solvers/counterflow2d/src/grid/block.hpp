// The 2-D mesh, cut into one rectangular block per rank, with a one-cell halo. Every field uses the same shape.
#pragma once
#include <mpi.h>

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

  // Fill the halos of `components` consecutive fields from the neighbours. First y, then the caller's boundary ghosts in y, then x (whole
  // rows, so that corners come along), then the caller's boundary ghosts in x. Collective over the neighbours.
  // Real: double or float.
  template <class Real>
  void exchange_y(Real* f, int components);
  template <class Real>
  void exchange_x(Real* f, int components);

 private:
  int nb_west_, nb_east_, nb_south_, nb_north_;
  template <class Real>
  Real* buffer(size_t n) {                   // room for n values to send and receive
    buffer_.resize((n * sizeof(Real) + sizeof(double) - 1) / sizeof(double));
    return reinterpret_cast<Real*>(buffer_.data());
  }
  std::vector<double> buffer_;
};

}  // namespace cf2d::grid
