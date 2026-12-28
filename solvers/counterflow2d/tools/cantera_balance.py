#!/usr/bin/env python3
"""Check the kernel's constant-pressure step with a source against Cantera's GRI-Mech 3.0 rates and SciPy's BDF (O-024). Needs Cantera, SciPy.
Usage: cantera_balance.py DT OUT [OUT ...]   OUT: what chem_check ... balance printed, same cells, one file per tolerance.
Standard pressure 1 bar, as OpenFOAM. Prints the largest error in T and in the main species, over the largest change of that species."""
import sys
import cantera as ct
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.integrate import solve_ivp

P = 1e5
dt = float(sys.argv[1])


def read(path):
    with open(path) as f:
        names = f.readline().split()
        return names, np.array([[float(v) for v in line.split()] for line in f])


names, first = read(sys.argv[2])
n = len(names)
base = ct.Solution("gri30.yaml")
sp = []
for s in base.species():
    s.thermo = ct.NasaPoly2(s.thermo.min_temp, s.thermo.max_temp, P, s.thermo.coeffs)
    sp.append(s)
gas = ct.Solution(thermo="ideal-gas", kinetics="gas", species=sp, reactions=base.reactions())
idx = np.array([gas.species_index(s) for s in names])
W = gas.molecular_weights[idx]


def reference(row):
    y0, src = row[:n + 1], row[n + 1:2 * n + 2]

    def f(_, y):
        m = np.maximum(y[:n], 0)
        T = y[n]
        rho = P / (ct.gas_constant * T * m.sum())
        full = np.zeros(gas.n_species); full[idx] = m
        gas.TDX = T, rho, full
        rho = gas.density_mole / m.sum()
        dn = gas.net_production_rates[idx] / rho + src[:n]
        h, cp = gas.standard_enthalpies_RT[idx] * ct.gas_constant * T, gas.standard_cp_R[idx] * ct.gas_constant
        return np.append(dn, (src[n] - h @ dn) / (m @ cp))

    s = solve_ivp(f, (0, dt), y0, method="BDF", rtol=1e-8, atol=np.append(np.full(n, 1e-17), 1e-7))
    return s.y[:, -1] if s.success else np.full(n + 1, np.nan)


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex:
        ref = np.array(list(ex.map(reference, first, chunksize=4)))
    main = [names.index(s) for s in ("CH4", "O2", "CO2", "H2O", "CO", "OH")]
    change = np.abs(ref[:, main] - first[:, main]).max(0)
    print(f"{len(ref)} cells, {np.isnan(ref).any(1).sum()} reference failures; largest T change {np.abs(ref[:, n] - first[:, n]).max():.1f} K")
    for path in sys.argv[2:]:
        out = read(path)[1][:, 2 * n + 2:]
        e = np.abs(out - ref)
        print(f"{path}: T {e[:, n].max():.2e} K; " + ", ".join(f"{names[i]} {e[:, i].max() / c:.1e}" for i, c in zip(main, change)) + f"; most negative Y {(out[:, :n] * W).min():.1e}")
