// RKL2: an explicit second-order Runge-Kutta-Legendre method whose stable step grows with the square of its stage count
// (Meyer, Balsara and Aslam, J. Comput. Phys. 257, 2014). For u' = M(u) over dt:
//   Y_1 = u + first * dt * M(u);   Y_j = mu Y_{j-1} + nu Y_{j-2} + (1 - mu - nu) u + dt (mu_t M(Y_{j-1}) + ga_t M(u)),  j = 2..stages
#pragma once
namespace cf2d::flow {

struct Rkl2 {
  int stages = 3;
  double first;
  explicit Rkl2(double ratio) {              // ratio: dt over the largest stable step of forward Euler
    while ((stages * stages + stages - 2) / 4.0 < ratio) stages += 2;
    w_ = 4.0 / (stages * stages + stages - 2);
    first = w_ / 3;
  }
  struct Stage { double mu, nu, mu_t, ga_t; };
  Stage stage(int j) const {
    const double mu = (2.0 * j - 1) / j * b(j) / b(j - 1), nu = -(j - 1.0) / j * b(j) / b(j - 2), mu_t = mu * w_;
    return {mu, nu, mu_t, -(1 - b(j - 1)) * mu_t};
  }

 private:
  static double b(int j) { return j < 2 ? 1.0 / 3 : (j * j + j - 2.0) / (2.0 * j * (j + 1)); }
  double w_;
};

}  // namespace cf2d::flow
