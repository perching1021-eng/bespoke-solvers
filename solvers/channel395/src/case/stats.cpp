#include "stats.hpp"
#include <cmath>
#include <cstdio>

namespace chan {

Stats::Stats(const core::Decomp& d, const Grid& g) : d_(d), g_(g), sum_(size_t(d.n[1]) * NQ, 0.0) {}

void Stats::sample(Channel& c) {
    c.fillGhosts();
    const core::Field &u = c.U[0], &v = c.U[1], &w = c.U[2];
    const double nu0 = c.params().nu;
    for (int k = 0; k < d_.n[2]; ++k)
        for (int j = 0; j < d_.n[1]; ++j) {
            double* s = &sum_[size_t(j) * NQ];
            for (int i = 0; i < d_.n[0]; ++i) {
                const double uc = 0.5 * (u(i, j, k) + u(i + 1, j, k));
                const double vc = 0.5 * (v(i, j, k) + v(i, j + 1, k));
                const double wc = 0.5 * (w(i, j, k) + w(i, j, k + 1));
                s[U] += uc;
                s[V] += vc;
                s[W] += wc;
                s[UU] += uc * uc;
                s[VV] += vc * vc;
                s[WW] += wc * wc;
                s[UV] += uc * vc;
                s[UW] += uc * wc;
                s[VW] += vc * wc;
                s[NUT] += c.nu(i, j, k) - nu0;
            }
        }
    wallSum_ += c.wallShear();
    ++nSample_;
}

void Stats::write(const std::string& path, const Channel& c, double tStart) const {
    const int Ny = d_.gn[1];
    std::vector<double> all(size_t(Ny) * NQ, 0.0);
    for (int j = 0; j < d_.n[1]; ++j)
        for (int q = 0; q < NQ; ++q) all[size_t(d_.off[1] + j) * NQ + q] = sum_[size_t(j) * NQ + q];
    if (d_.rank == 0)
        MPI_Reduce(MPI_IN_PLACE, all.data(), int(all.size()), MPI_DOUBLE, MPI_SUM, 0, d_.comm);
    else
        MPI_Reduce(all.data(), nullptr, int(all.size()), MPI_DOUBLE, MPI_SUM, 0, d_.comm);
    if (d_.rank != 0) return;

    FILE* f = std::fopen(path.c_str(), "w");
    if (!f) {
        std::fprintf(stderr, "Stats: cannot write %s\n", path.c_str());
        return;
    }
    const double nPlane = double(d_.gn[0]) * d_.gn[2] * std::max<long>(nSample_, 1);
    const double fMean = nForce_ ? forceSum_ / nForce_ : 0.0;
    const double tauW = nSample_ ? wallSum_ / nSample_ : 0.0;
    const double h = 0.5 * g_.ax[1].length;
    std::fprintf(f, "# channel395 statistics: time average over t = %.3f .. %.3f, %ld samples (%ld steps)\n", tStart,
                 c.time(), nSample_, nForce_);
    std::fprintf(f, "# nu %.6e  Ubar %.6e  h %.6f\n", c.params().nu, c.params().Ubar, h);
    std::fprintf(f, "# mean_force %.8e  utau_force %.8e   (utau^2 = force * h)\n", fMean, std::sqrt(fMean * h));
    std::fprintf(f, "# mean_wall_shear %.8e  utau_wall %.8e   (utau^2 = nu dU/dy at the wall)\n", tauW,
                 std::sqrt(std::fabs(tauW)));
    std::fprintf(f, "# j y U V W uu vv ww uv uw vw nut   (raw means: second moments not centred)\n");
    for (int j = 0; j < Ny; ++j) {
        std::fprintf(f, "%d %.10e", j, g_.ax[1].centre[j]);
        for (int q = 0; q < NQ; ++q) std::fprintf(f, " %.10e", all[size_t(j) * NQ + q] / nPlane);
        std::fprintf(f, "\n");
    }
    std::fclose(f);
}

}  // namespace chan
