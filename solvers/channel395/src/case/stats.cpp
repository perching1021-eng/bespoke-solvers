#include "stats.hpp"
#include <algorithm>
#include <cmath>
#include <cstdio>

namespace chan {

Stats::Stats(const core::Decomp& d, const Grid& g) : d_(d), g_(g) {
    for (Window& w : w_) w.sum.assign(size_t(d.n[1]) * NQ, 0.0);
}

void Stats::begin(double t) {
    w_[0].t0 = w_[0].t1 = t;
    cur_ = 0;
}

void Stats::split(double t) {
    w_[0].t1 = t;
    w_[1].t0 = w_[1].t1 = t;
    cur_ = 1;
}

void Stats::addForce(double f, double t, double wt) {
    Window& w = w_[cur_];
    w.forceSum += wt * f;
    w.wForce += wt;
    ++w.nForce;
    w.t1 = t;
}

double Stats::meanForce() const {
    const double n = w_[0].wForce + w_[1].wForce;
    return n > 0 ? (w_[0].forceSum + w_[1].forceSum) / n : 0.0;
}

void Stats::sample(Channel& c, double wt) {
    c.fillGhosts();
    Window& win = w_[cur_];
    const core::Field &u = c.U[0], &v = c.U[1], &w = c.U[2];
    const double nu0 = c.params().nu;
    for (int k = 0; k < d_.n[2]; ++k)
        for (int j = 0; j < d_.n[1]; ++j) {
            double* s = &win.sum[size_t(j) * NQ];
            for (int i = 0; i < d_.n[0]; ++i) {
                const double uc = 0.5 * (u(i, j, k) + u(i + 1, j, k));
                const double vc = 0.5 * (v(i, j, k) + v(i, j + 1, k));
                const double wc = 0.5 * (w(i, j, k) + w(i, j, k + 1));
                s[U] += wt * uc;
                s[V] += wt * vc;
                s[W] += wt * wc;
                s[UU] += wt * (uc * uc);
                s[VV] += wt * (vc * vc);
                s[WW] += wt * (wc * wc);
                s[UV] += wt * (uc * vc);
                s[UW] += wt * (uc * wc);
                s[VW] += wt * (vc * wc);
                s[NUT] += wt * (c.nu(i, j, k) - nu0);
                s[UUF] += wt * (u(i, j, k) * u(i, j, k));   // u's own face i - 1/2: same y as the centre
                s[WWF] += wt * (w(i, j, k) * w(i, j, k));   // w's own face k - 1/2: same y as the centre
                s[VF] += wt * v(i, j, k);                    // v's own face j - 1/2 (the wall face holds 0)
                s[VVF] += wt * (v(i, j, k) * v(i, j, k));
            }
        }
    win.wallSum += wt * c.wallShear();
    win.wSample += wt;
    ++win.nSample;
}

// One window -> the profile CSV contract (docs/validation-protocol.md §3). Moments are centred per row
// (<u'u'> = <uu> - <u>^2, ...), then the two halves of the channel are folded onto the lower wall:
// U, uu, vv, ww, nut are symmetric about the centreline, uv is antisymmetric (it keeps the lower wall's
// sign, as in the DNS files).
// face (O-019): uu, vv, ww are the variances of the face values themselves. u's and w's plane means equal the centre means (periodic
// in x for u, in z for w), so they are centred with the same <u>, <w>. v's faces sit at the y-faces: its variance is formed there
// (centred with the face mean) and the profile's rms (A-063) is interpolated linearly in y to the centres (the top wall face, not sampled, has
// v = 0), as compare.py interpolates every profile to MKM's points. U, uv and nut are as in profile.csv: uv needs u and v at one
// point, so each is averaged once, as there.
void Stats::writeCsv(const std::string& path, const double* all, const Window& w, const Channel& c,
                     const std::string& solver, const char* label, bool face) const {
    FILE* f = std::fopen(path.c_str(), "w");
    if (!f) {
        std::fprintf(stderr, "Stats: cannot write %s\n", path.c_str());
        return;
    }
    const Axis& ay = g_.ax[1];
    const int Ny = ay.N;
    const double h = 0.5 * ay.length, y0 = ay.node[0], y1 = ay.node[Ny];
    const double n = double(d_.gn[0]) * d_.gn[2] * (w.wSample > 0 ? w.wSample : 1.0);
    const double fMean = w.wForce > 0 ? w.forceSum / w.wForce : 0.0;
    const double tauW = w.wSample > 0 ? w.wallSum / w.wSample : 0.0;
    std::fprintf(f, "# case: channel395\n# solver: %s\n", solver.c_str());
    std::fprintf(f, "# nu: %.10g\n# delta: %.10g\n", c.params().nu, h);
    if (fMean > 0)
        std::fprintf(f, "# u_tau: %.10g   (mean driving force f: u_tau^2 = f delta)\n", std::sqrt(fMean * h));
    std::fprintf(f, "# u_tau_wall: %.10g   (nu dU/dy from the first cell centre; viscous part only)\n",
                 std::sqrt(std::fabs(tauW)));
    std::fprintf(f, "# averaging: t0=%.6f, t1=%.6f, samples=%ld, steps=%ld\n", w.t0, w.t1, w.nSample, w.nForce);
    std::fprintf(f, "# window: %s\n", label);
    if (face)
        std::fprintf(f, "# statistic: uu, vv, ww = variances of u, v, w at their own faces (no centre average; vv formed at the "
                        "y-faces, its rms interpolated linearly to the centres (A-063); O-019); U, uv, nut as profile.csv\n");
    std::fprintf(f, "# columns: y_over_delta folded; U, uu, vv, ww, uv centred, simulation units; nut = mean eddy "
                    "viscosity (extra)\n");
    std::fprintf(f, "y_over_delta,U,uu,vv,ww,uv,nut\n");
    auto m = [&](int j, int q) { return all[size_t(j) * NQ + q] / n; };
    auto centred = [&](int j, int qq, int a, int b) { return m(j, qq) - m(j, a) * m(j, b); };
    // face: v's variance at face j (node[j]); face Ny is the top wall (v = 0). A-063 (C3, external re-audit): v_rms, not the variance,
    // is interpolated linearly in y to centre j, then squared. Near a wall v'v' ~ y^4, so the variance's linear interpolation from
    // the wall's 0 gave 4.99x the DNS value at the first centre of the scorecard mesh (y+ 1.9) and 1.24x at the second; v_rms
    // gives 2.49x and 1.01x (MKM 395 at the faces, record a063-batch-c).
    auto vvFace = [&](int jf) { return jf >= Ny ? 0.0 : centred(jf, VVF, VF, VF); };
    auto vvAt = [&](int j) {
        if (!face) return centred(j, VV, V, V);
        const double t = (ay.centre[j] - ay.node[j]) / (ay.node[j + 1] - ay.node[j]);
        const double r = (1 - t) * std::sqrt(std::max(vvFace(j), 0.0)) + t * std::sqrt(std::max(vvFace(j + 1), 0.0));
        return r * r;
    };
    for (int j = 0; j < (Ny + 1) / 2; ++j) {
        const int jp = Ny - 1 - j;   // mirror row (== j for the middle row of an odd Ny)
        const double yod = 0.5 * ((ay.centre[j] - y0) + (y1 - ay.centre[jp])) / h;
        const double U_ = 0.5 * (m(j, U) + m(jp, U));
        const int qu = face ? UUF : UU, qw = face ? WWF : WW;
        const double uu = 0.5 * (centred(j, qu, U, U) + centred(jp, qu, U, U));
        const double vv = 0.5 * (vvAt(j) + vvAt(jp));
        const double ww = 0.5 * (centred(j, qw, W, W) + centred(jp, qw, W, W));
        const double uv = 0.5 * (centred(j, UV, U, V) - centred(jp, UV, U, V));
        const double nut = 0.5 * (m(j, NUT) + m(jp, NUT));
        std::fprintf(f, "%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e\n", yod, U_, uu, vv, ww, uv, nut);
    }
    std::fclose(f);
}

bool Stats::write(const std::string& dir, const Channel& c, const std::string& solver, bool halves) const {
    const int Ny = d_.gn[1];
    const size_t stride = size_t(Ny) * NQ;
    std::vector<double> all(2 * stride, 0.0);
    for (int h = 0; h < 2; ++h)
        for (int j = 0; j < d_.n[1]; ++j)
            for (int q = 0; q < NQ; ++q)
                all[h * stride + size_t(d_.off[1] + j) * NQ + q] = w_[h].sum[size_t(j) * NQ + q];
    if (d_.rank == 0)
        MPI_Reduce(MPI_IN_PLACE, all.data(), int(all.size()), MPI_DOUBLE, MPI_SUM, 0, d_.comm);
    else
        MPI_Reduce(all.data(), nullptr, int(all.size()), MPI_DOUBLE, MPI_SUM, 0, d_.comm);
    if (d_.rank != 0) return false;

    // Full window = both halves.
    Window full;
    full.nSample = w_[0].nSample + w_[1].nSample;
    full.nForce = w_[0].nForce + w_[1].nForce;
    full.wallSum = w_[0].wallSum + w_[1].wallSum;
    full.forceSum = w_[0].forceSum + w_[1].forceSum;
    full.wSample = w_[0].wSample + w_[1].wSample;
    full.wForce = w_[0].wForce + w_[1].wForce;
    full.t0 = w_[0].t0;
    full.t1 = cur_ == 1 ? w_[1].t1 : w_[0].t1;
    std::vector<double> sum(stride);
    for (size_t i = 0; i < stride; ++i) sum[i] = all[i] + all[stride + i];

    // profiles.dat: the original table (raw moments, both walls) for tools/profiles.py.
    const std::string dat = dir + "/profiles.dat";
    FILE* f = std::fopen(dat.c_str(), "w");
    if (!f) {
        std::fprintf(stderr, "Stats: cannot write %s\n", dat.c_str());
    } else {
        const double nPlane = double(d_.gn[0]) * d_.gn[2] * (full.wSample > 0 ? full.wSample : 1.0);
        const double fMean = full.wForce > 0 ? full.forceSum / full.wForce : 0.0;
        const double tauW = full.wSample > 0 ? full.wallSum / full.wSample : 0.0;
        const double h = 0.5 * g_.ax[1].length;
        std::fprintf(f, "# channel395 statistics: time average over t = %.3f .. %.3f, %ld samples (%ld steps)\n",
                     full.t0, full.t1, full.nSample, full.nForce);
        std::fprintf(f, "# nu %.6e  Ubar %.6e  h %.6f\n", c.params().nu, c.params().Ubar, h);
        std::fprintf(f, "# mean_force %.8e  utau_force %.8e   (utau^2 = force * h)\n", fMean, std::sqrt(fMean * h));
        std::fprintf(f, "# mean_wall_shear %.8e  utau_wall %.8e   (utau^2 = nu dU/dy at the wall)\n", tauW,
                     std::sqrt(std::fabs(tauW)));
        std::fprintf(f, "# j y U V W uu vv ww uv uw vw nut uuf wwf vf vvf yf   (raw means: second moments not centred; uuf, wwf, vf, "
                        "vvf at the faces; vf, vvf at the y-face yf = node j, below centre j)\n");
        for (int j = 0; j < Ny; ++j) {
            std::fprintf(f, "%d %.10e", j, g_.ax[1].centre[j]);
            for (int q = 0; q < NQ; ++q) std::fprintf(f, " %.10e", sum[size_t(j) * NQ + q] / nPlane);
            std::fprintf(f, " %.10e\n", g_.ax[1].node[j]);
        }
        std::fclose(f);
    }

    writeCsv(dir + "/profile.csv", sum.data(), full, c, solver, "full");
    writeCsv(dir + "/profile_face.csv", sum.data(), full, c, solver, "full", true);
    if (!halves || w_[0].nSample == 0 || w_[1].nSample == 0) return false;
    writeCsv(dir + "/profile_h1.csv", all.data(), w_[0], c, solver, "first half");
    writeCsv(dir + "/profile_h2.csv", all.data() + stride, w_[1], c, solver, "second half");
    writeCsv(dir + "/profile_face_h1.csv", all.data(), w_[0], c, solver, "first half", true);
    writeCsv(dir + "/profile_face_h2.csv", all.data() + stride, w_[1], c, solver, "second half", true);
    return true;
}

}  // namespace chan
