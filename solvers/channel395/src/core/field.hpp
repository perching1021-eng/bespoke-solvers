// A cell-centred scalar field on this rank's box, with one ghost layer.
//
// Interior cells are i = 0..n0-1, j = 0..n1-1, k = 0..n2-1. Ghost cells sit at
// index -1 and n on each side. Storage is one contiguous array, x fastest:
//     v[(i+1) + s1*(j+1) + s2*(k+1)],  s1 = n0+2,  s2 = (n0+2)*(n1+2).
// Ghosts are filled from the neighbouring ranks by core::exchange() (comm.hpp), which
// fills the 6 face layers, or core::exchangeAll(), which also fills edges and corners
// (the staggered stress and WALE stencils read e.g. u(i, j+1, k) beside nu at an edge).
//
// A vector field is three scalar fields (one per component), so each component
// is a plain contiguous array: OpenFOAM also solves U component by component.
#pragma once
#include <array>
#include <vector>

namespace core {

struct Field {
    std::array<int, 3> n{};
    long s1 = 0, s2 = 0;
    std::vector<double> v;

    Field() = default;
    explicit Field(std::array<int, 3> nn, double init = 0.0)
        : n(nn), s1(nn[0] + 2), s2(long(nn[0] + 2) * (nn[1] + 2)),
          v(size_t(s2) * (nn[2] + 2), init) {}

    long idx(int i, int j, int k) const { return (i + 1) + s1 * (j + 1) + s2 * (k + 1); }
    double& operator()(int i, int j, int k) { return v[idx(i, j, k)]; }
    double operator()(int i, int j, int k) const { return v[idx(i, j, k)]; }

    // Set every interior cell; ghosts are left alone.
    template <class F> void setInterior(F f) {
        for (int k = 0; k < n[2]; ++k)
            for (int j = 0; j < n[1]; ++j)
                for (int i = 0; i < n[0]; ++i) (*this)(i, j, k) = f(i, j, k);
    }
};

struct VecField {
    Field c[3];
    VecField() = default;
    explicit VecField(std::array<int, 3> nn, double init = 0.0)
        : c{Field(nn, init), Field(nn, init), Field(nn, init)} {}
    Field& operator[](int d) { return c[d]; }
    const Field& operator[](int d) const { return c[d]; }
};

}  // namespace core
