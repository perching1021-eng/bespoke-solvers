// exp and log that the compiler can vectorise inside "#pragma omp simd" loops on any ISA (no intrinsics, no vector library).
// Relative error below 1e-15 for normal arguments; exp clamps its argument to [-700, 700]. Do not compile with -ffast-math.
#pragma once
#include <cstdint>
#include <cstring>

namespace cf2d::chemistry {

inline double bits_to_double(std::int64_t i) { double d; std::memcpy(&d, &i, sizeof d); return d; }
inline std::int64_t double_to_bits(double d) { std::int64_t i; std::memcpy(&i, &d, sizeof i); return i; }

// By value, for "omp simd" loops. std::max returns a reference: nested calls on temporaries came out wrong there with GCC 11 -O3 (found with
// max(max(a[i], b * c[i]), max(d, e[i]))), and single ones often stop the vectoriser.
inline double vmax(double a, double b) { return a > b ? a : b; }

inline double vexp(double x) {
  constexpr double shift = 6755399441055744.0;                       // 1.5 * 2^52: rounds to an integer held in the low bits
  x = x < -700.0 ? -700.0 : x;
  x = x > 700.0 ? 700.0 : x;
  const double kd = x * 1.4426950408889634074 + shift;
  const std::int64_t k = double_to_bits(kd);
  const double n = kd - shift;
  const double r = (x - n * 6.93147180369123816490e-01) - n * 1.90821492927058770002e-10;
  double p = 1.0 / 6227020800.0;
  p = p * r + 1.0 / 479001600.0;
  p = p * r + 1.0 / 39916800.0;
  p = p * r + 1.0 / 3628800.0;
  p = p * r + 1.0 / 362880.0;
  p = p * r + 1.0 / 40320.0;
  p = p * r + 1.0 / 5040.0;
  p = p * r + 1.0 / 720.0;
  p = p * r + 1.0 / 120.0;
  p = p * r + 1.0 / 24.0;
  p = p * r + 1.0 / 6.0;
  p = p * r + 0.5;
  p = p * r + 1.0;
  p = p * r + 1.0;
  return p * bits_to_double(static_cast<std::int64_t>(static_cast<std::uint64_t>(k + 1023) << 52));
}

inline double vlog(double x) {                                       // x > 0, normal
  const std::int64_t b = double_to_bits(x);
  double e = bits_to_double((b >> 52) | 0x4330000000000000LL) - 4503599627370496.0 - 1023.0;
  double m = bits_to_double((b & 0x000FFFFFFFFFFFFFLL) | 0x3FF0000000000000LL);
  const bool big = m > 1.4142135623730951;
  m = big ? 0.5 * m : m;
  e = big ? e + 1.0 : e;
  const double f = (m - 1.0) / (m + 1.0), s = f * f;
  double p = 1.0 / 21.0;
  p = p * s + 1.0 / 19.0;
  p = p * s + 1.0 / 17.0;
  p = p * s + 1.0 / 15.0;
  p = p * s + 1.0 / 13.0;
  p = p * s + 1.0 / 11.0;
  p = p * s + 1.0 / 9.0;
  p = p * s + 1.0 / 7.0;
  p = p * s + 1.0 / 5.0;
  p = p * s + 1.0 / 3.0;
  p = p * s + 1.0;
  return e * 6.93147180369123816490e-01 + (2.0 * f * p + e * 1.90821492927058770002e-10);
}

}  // namespace cf2d::chemistry
