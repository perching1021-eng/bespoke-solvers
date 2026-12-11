// Pressure-related operators of the channel395 solver (notes/08 §3, §5).
#pragma once
#include <vector>
#include "../core/decomp.hpp"
#include "../core/field.hpp"
#include "grid.hpp"

namespace chan {

// The y part of the pressure Laplacian L = DG for every global y cell j:
//   a[j]*p[j-1] + b[j]*p[j] + c[j]*p[j+1],
//   a[j] = 1/(dy_j h_j), c[j] = 1/(dy_j h_{j+1}), b[j] = -(a[j] + c[j]);
// a[0] = c[Ny-1] = 0 because no flow crosses the walls.
void pressureCoeffsY(const Axis& y, std::vector<double>& a, std::vector<double>& b,
                     std::vector<double>& c);

// The spacing of an axis that must be uniform (x, z: the FFT needs it).
// Aborts if the widths differ by more than 1e-12 relative.
double uniformSpacing(const Axis& ax, const core::Decomp& d);

// out = L p on the interior, written directly as a stencil (an independent
// implementation, used to test the FFT solver). p's ghosts must be current.
void applyPressureLaplacian(const core::Field& p, core::Field& out, const Grid& g,
                            const core::Decomp& d);

}  // namespace chan
