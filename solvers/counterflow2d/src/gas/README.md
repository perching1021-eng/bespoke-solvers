# Module: gas

**Owner of last major change:** aniruddh · **Task(s):** O-026 · **ADR:** 0011

## Purpose
Temperature, density, viscosity and conductivity from the transported scalars, with OpenFOAM's gas model (`cases/counterflow2d/README.md`), for any mechanism.

## Interface
```cpp
Gas g(mechanism, inert, pressure);
g.state(m, q, T, rho, mu, alpha);        // m cells; q[s] points at scalar s. T: first guess in, result out
g.expansion(m, q, dq, T, s);             // -D(ln rho)/Dt from the material rates dq
g.scalars(mass_fractions, T);            // one gas, e.g. an inlet
```
**The scalars.** `q[s]` is $n_s = Y_s/W_s$ [kmol/kg]. The slot of the inert species holds the sensible enthalpy $h$ [J/kg] instead, because $n_{N_2}$ follows from
$\sum Y = 1$. So there are as many scalars as species.

## Algorithm
$\rho = p/(R\,T\sum n_s)$. $T$ from $h$ by Newton, until the correction is below 1e-3 K; the error left is its square. $\mu$ is Sutherland's law with one set of constants
for every species, as in both tutorials (they are constants in `gas.cpp`). $\alpha = \kappa/c_p$ with $\kappa = \mu(1.32\,c_v + 1.77\,R/\bar W)$.
$$-\frac{D\ln\rho}{Dt} = \frac{1}{c_p T}\Big(\frac{Dh}{Dt} - \sum_s h_s \frac{Dn_s}{Dt}\Big) + \frac{\sum_s Dn_s/Dt}{\sum_s n_s}$$

## Performance notes
Batches of 64 cells, species in the outer loop, so that the inner loop vectorises over cells.

## Tests
Through `tests/test_flow.cpp` (heat release of the settled flame).
