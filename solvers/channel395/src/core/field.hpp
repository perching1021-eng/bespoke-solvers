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

// FieldT<T>: the scalar type is a template parameter so that a few work arrays can be FP32 (A-046: the RK tendencies,
// `momentum.tendency_fp32`, default since 2026-12-16). Field = FieldT<double> is the solver's field everywhere else, unchanged.
template <class T>
struct FieldT {
    std::array<int, 3> n{};
    long s1 = 0, s2 = 0;
    std::vector<T> v;

    FieldT() = default;
    explicit FieldT(std::array<int, 3> nn, T init = T(0))
        : n(nn), s1(nn[0] + 2), s2(long(nn[0] + 2) * (nn[1] + 2)),
          v(size_t(s2) * (nn[2] + 2), init) {}

    long idx(int i, int j, int k) const { return (i + 1) + s1 * (j + 1) + s2 * (k + 1); }
    T& operator()(int i, int j, int k) { return v[idx(i, j, k)]; }
    T operator()(int i, int j, int k) const { return v[idx(i, j, k)]; }

    // Set every interior cell; ghosts are left alone.
    template <class F> void setInterior(F f) {
        for (int k = 0; k < n[2]; ++k)
            for (int j = 0; j < n[1]; ++j)
                for (int i = 0; i < n[0]; ++i) (*this)(i, j, k) = f(i, j, k);
    }
};

using Field = FieldT<double>;

template <class T>
struct VecFieldT {
    FieldT<T> c[3];
    VecFieldT() = default;
    explicit VecFieldT(std::array<int, 3> nn, T init = T(0))
        : c{FieldT<T>(nn, init), FieldT<T>(nn, init), FieldT<T>(nn, init)} {}
    FieldT<T>& operator[](int d) { return c[d]; }
    const FieldT<T>& operator[](int d) const { return c[d]; }
};

using VecField = VecFieldT<double>;

}  // namespace core
