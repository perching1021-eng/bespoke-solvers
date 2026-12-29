#include "flow/pressure.hpp"

#include <algorithm>
#include <cmath>

namespace cf2d::flow {
namespace {

int part(int n, int parts, int k) { return static_cast<int>(static_cast<long>(n) * k / parts); }

// Whole x lines: every rank takes a share of the rows of its own row of blocks, so this remap stays within that row.
Remap::Rect x_lines(const grid::Block& b) {
  const int a = b.rank % b.px;
  return {0, b.gnx, b.y0 + part(b.ny, b.px, a), b.y0 + part(b.ny, b.px, a + 1)};
}
Remap::Rect y_lines(const grid::Block& b) { return {part(b.gnx, b.ranks, b.rank), part(b.gnx, b.ranks, b.rank + 1), 0, b.gny}; }

}  // namespace

Remap::Remap(MPI_Comm comm, const Rect& from, const Rect& to) : comm_(comm), from_(from), to_(to) {
  int p;
  MPI_Comm_size(comm, &p);
  auto fill = [&](const Rect& mine, const Rect& theirs, Side& s) {
    std::vector<Rect> all(p);
    MPI_Allgather(&theirs, 4, MPI_INT, all.data(), 4, MPI_INT, comm);
    int total = 0;
    for (const Rect& r : all) {
      Rect c{std::max(mine.x0, r.x0), std::min(mine.x1, r.x1), std::max(mine.y0, r.y0), std::min(mine.y1, r.y1)};
      const int n = std::max(0, c.x1 - c.x0) * std::max(0, c.y1 - c.y0);
      s.rect.push_back(c);
      s.count.push_back(n);
      s.offset.push_back(total);
      total += n;
    }
    return total;
  };
  const int a = fill(from, to, cut_), b = fill(to, from, back_);
  send_.resize(std::max(a, b));
  recv_.resize(std::max(a, b));
}

void Remap::run(const double* a, double* b, const Rect& ra, const Rect& rb, const Side& out, const Side& in) {
  for (size_t p = 0; p < out.rect.size(); ++p) {
    if (!out.count[p]) continue;
    const Rect& c = out.rect[p];
    double* s = &send_[out.offset[p]];
    for (int j = c.y0; j < c.y1; ++j) s = std::copy_n(a + long(j - ra.y0) * (ra.x1 - ra.x0) + (c.x0 - ra.x0), c.x1 - c.x0, s);
  }
  MPI_Alltoallv(send_.data(), out.count.data(), out.offset.data(), MPI_DOUBLE, recv_.data(), in.count.data(), in.offset.data(), MPI_DOUBLE, comm_);
  for (size_t p = 0; p < in.rect.size(); ++p) {
    if (!in.count[p]) continue;
    const Rect& c = in.rect[p];
    const double* s = &recv_[in.offset[p]];
    for (int j = c.y0; j < c.y1; ++j, s += c.x1 - c.x0) std::copy_n(s, c.x1 - c.x0, b + long(j - rb.y0) * (rb.x1 - rb.x0) + (c.x0 - rb.x0));
  }
}

Pressure::Pressure(grid::Block& b, double dx, double dy)
    : b_(b), dx_(dx), dy_(dy), block_{b.x0, b.x0 + b.nx, b.y0, b.y0 + b.ny}, lines_x_(x_lines(b)), lines_y_(y_lines(b)),
      to_x_(b.comm, block_, lines_x_), to_y_(b.comm, lines_x_, lines_y_), own_(b.nx * b.ny), r_(b.size()), z_(b.size()), d_(b.size()), ad_(b.size()) {
  const int rows = lines_x_.y1 - lines_x_.y0, modes = lines_y_.x1 - lines_y_.x0, nx = b.gnx, ny = b.gny;
  xl_.resize(std::max(1, rows * nx));
  yl_.resize(std::max(1, modes * ny));
  if (rows) {
    const fftw_r2r_kind fwd = FFTW_REDFT10, inv = FFTW_REDFT01;
    dct_ = fftw_plan_many_r2r(1, &nx, rows, xl_.data(), nullptr, 1, nx, xl_.data(), nullptr, 1, nx, &fwd, FFTW_ESTIMATE);
    idct_ = fftw_plan_many_r2r(1, &nx, rows, xl_.data(), nullptr, 1, nx, xl_.data(), nullptr, 1, nx, &inv, FFTW_ESTIMATE);
    if (!dct_ || !idct_) grid::fatal("no FFTW plan");
  }
  pivot_.resize(yl_.size());
  lower_.resize(yl_.size());
  const double o = 1 / (dy * dy);
  for (int k = 0; k < modes; ++k) {
    const double s = 2 / dx * std::sin(M_PI * (lines_y_.x0 + k) / (2.0 * nx)), l = -s * s;
    for (int j = 0; j < ny; ++j) {
      double diag = l - 2 * o;
      if (j == 0 || j == ny - 1) diag -= o;                                     // x = 0 on the outlet face
      const double e = j ? o * pivot_[(j - 1) * modes + k] : 0;
      lower_[j * modes + k] = e;
      pivot_[j * modes + k] = 1 / (diag - e * o);
    }
  }
}

Pressure::~Pressure() {
  if (dct_) fftw_destroy_plan(dct_);
  if (idct_) fftw_destroy_plan(idct_);
}

void Pressure::precondition(const grid::Field& r, grid::Field& z) {
  const int nx = b_.nx, ny = b_.ny, gny = b_.gny, modes = lines_y_.x1 - lines_y_.x0;
  for (int j = 0; j < ny; ++j) std::copy_n(&r[b_.at(0, j)], nx, &own_[j * nx]);
  to_x_.forward(own_.data(), xl_.data());
  if (dct_) fftw_execute(dct_);
  to_y_.forward(xl_.data(), yl_.data());
  const double o = 1 / (dy_ * dy_);
  for (int j = 1; j < gny; ++j)
#pragma omp simd
    for (int k = 0; k < modes; ++k) yl_[j * modes + k] -= lower_[j * modes + k] * yl_[(j - 1) * modes + k];
#pragma omp simd
  for (int k = 0; k < modes; ++k) yl_[(gny - 1) * modes + k] *= pivot_[(gny - 1) * modes + k];
  for (int j = gny - 2; j >= 0; --j)
#pragma omp simd
    for (int k = 0; k < modes; ++k) yl_[j * modes + k] = (yl_[j * modes + k] - o * yl_[(j + 1) * modes + k]) * pivot_[j * modes + k];
  to_y_.backward(yl_.data(), xl_.data());
  if (idct_) fftw_execute(idct_);
  to_x_.backward(xl_.data(), own_.data());
  const double scale = 1 / (2.0 * b_.gnx);
  for (int j = 0; j < ny; ++j)
    for (int i = 0; i < nx; ++i) z[b_.at(i, j)] = own_[j * nx + i] * scale;
}

void Pressure::ghosts(grid::Field& x) {
  b_.exchange_y(x.data(), 1);
  if (b_.south) for (int i = -1; i <= b_.nx; ++i) x[b_.at(i, -1)] = -x[b_.at(i, 0)];
  if (b_.north) for (int i = -1; i <= b_.nx; ++i) x[b_.at(i, b_.ny)] = -x[b_.at(i, b_.ny - 1)];
  b_.exchange_x(x.data(), 1);
  if (b_.west) for (int j = -1; j <= b_.ny; ++j) x[b_.at(-1, j)] = x[b_.at(0, j)];
  if (b_.east) for (int j = -1; j <= b_.ny; ++j) x[b_.at(b_.nx, j)] = x[b_.at(b_.nx - 1, j)];
}

int Pressure::solve(const double* rx, const double* ry, const grid::Field& f, grid::Field& x, double tol, double floor) {
  const int nx = b_.nx, ny = b_.ny, row = b_.row();
  const double cx = 1 / (dx_ * dx_), cy = 1 / (dy_ * dy_);
  std::fill(x.begin(), x.end(), 0.);
  r_ = f;
  double ff = 0, rz_old = 1, rr;
  for (int j = 0; j < ny; ++j)
    for (int i = 0; i < nx; ++i) ff += f[b_.at(i, j)] * f[b_.at(i, j)];
  MPI_Allreduce(MPI_IN_PLACE, &ff, 1, MPI_DOUBLE, MPI_SUM, b_.comm);
  const double low = floor * floor * b_.gnx * b_.gny;
  first = std::sqrt(ff / (double(b_.gnx) * b_.gny));
  if (study) {                                // least squares: the smallest |f - sum c_i A x_i|, by Gram-Schmidt on the A x_i
    std::vector<grid::Field> q;
    grid::Field left = f;
    auto dot = [&](const grid::Field& a, const grid::Field& b) {
      double s = 0;
      for (int j = 0; j < ny; ++j)
        for (int i = 0; i < nx; ++i) s += a[b_.at(i, j)] * b[b_.at(i, j)];
      MPI_Allreduce(MPI_IN_PLACE, &s, 1, MPI_DOUBLE, MPI_SUM, b_.comm);
      return s;
    };
    for (int m = 0; m < 4; ++m) {
      if (m < int(old_.size())) {
        grid::Field a(f.size(), 0.);
        const grid::Field& o = old_[m];
        for (int j = 0; j < ny; ++j)
          for (int i = 0; i < nx; ++i) {
            const int k = b_.at(i, j);
            a[k] = cx * (rx[k + 1] * (o[k + 1] - o[k]) - rx[k] * (o[k] - o[k - 1])) + cy * (ry[k + row] * (o[k + row] - o[k]) - ry[k] * (o[k] - o[k - row]));
          }
        for (int twice = 0; twice < 2; ++twice)
          for (const auto& e : q) { const double c = dot(a, e); for (size_t k = 0; k < a.size(); ++k) a[k] -= c * e[k]; }
        const double s = std::sqrt(dot(a, a));
        if (s > 0) {
          for (double& v : a) v /= s;
          const double c = dot(left, a);
          for (size_t k = 0; k < a.size(); ++k) left[k] -= c * a[k];
          q.push_back(std::move(a));
        }
      }
      guess[m] = ff > 0 ? std::sqrt(dot(left, left) / ff) : 0;
    }
  }
  int it = 0;
  if (ff > low) for (;;) {
    precondition(r_, z_);
    double rz = 0;
    for (int j = 0; j < ny; ++j)
      for (int i = 0; i < nx; ++i) rz += r_[b_.at(i, j)] * z_[b_.at(i, j)];
    MPI_Allreduce(MPI_IN_PLACE, &rz, 1, MPI_DOUBLE, MPI_SUM, b_.comm);
    const double beta = it ? rz / rz_old : 0;
    rz_old = rz;
    for (int j = 0; j < ny; ++j)
      for (int i = 0; i < nx; ++i) { const int k = b_.at(i, j); d_[k] = z_[k] + beta * d_[k]; }
    ghosts(d_);
    double dad = 0;
    for (int j = 0; j < ny; ++j)
      for (int i = 0; i < nx; ++i) {         // the ghosts make the wall fluxes zero and the outlet ones 2 x / dy
        const int k = b_.at(i, j);
        ad_[k] = cx * (rx[k + 1] * (d_[k + 1] - d_[k]) - rx[k] * (d_[k] - d_[k - 1])) + cy * (ry[k + row] * (d_[k + row] - d_[k]) - ry[k] * (d_[k] - d_[k - row]));
        dad += d_[k] * ad_[k];
      }
    MPI_Allreduce(MPI_IN_PLACE, &dad, 1, MPI_DOUBLE, MPI_SUM, b_.comm);
    const double a = rz / dad;
    rr = 0;
    for (int j = 0; j < ny; ++j)
      for (int i = 0; i < nx; ++i) {
        const int k = b_.at(i, j);
        x[k] += a * d_[k];
        r_[k] -= a * ad_[k];
        rr += r_[k] * r_[k];
      }
    MPI_Allreduce(MPI_IN_PLACE, &rr, 1, MPI_DOUBLE, MPI_SUM, b_.comm);
    ++it;
    if (rr <= std::max(tol * tol * ff, low)) break;
    if (it == 200) grid::fatal("the pressure solve did not converge in 200 iterations");
  }
  ghosts(x);
  if (study) { old_.insert(old_.begin(), x); if (old_.size() > 4) old_.pop_back(); }
  return it;
}

}  // namespace cf2d::flow
