#!/usr/bin/env python3
"""Compare chem_check's reaction rates with Cantera's GRI-Mech 3.0 at the same T and concentrations (O-024). Needs Cantera.
Usage: chem_check REACTIONS THERMO rates FILE STRIDE | cantera_rates.py
GRI's entropies are for 1 atm. OpenFOAM uses them with a standard pressure of 1 bar, so the second comparison does the same in Cantera."""
import sys
import cantera as ct
import numpy as np

names = sys.stdin.readline().split()
rows = np.array([[float(v) for v in line.split()] for line in sys.stdin])
n = len(names)


def solution(p_std):
    base = ct.Solution("gri30.yaml")
    sp = []
    for s in base.species():
        s.thermo = ct.NasaPoly2(s.thermo.min_temp, s.thermo.max_temp, p_std, s.thermo.coeffs)
        sp.append(s)
    return ct.Solution(thermo="ideal-gas", kinetics="gas", species=sp, reactions=base.reactions())


for label, p in (("Cantera at 1 atm", ct.one_atm), ("Cantera with OpenFOAM's 1 bar", 1e5)):
    gas = solution(p)
    idx = [gas.species_index(s) for s in names]
    worst, err = np.zeros(n), []
    ref = np.zeros((len(rows), n))
    for k, r in enumerate(rows):
        c = np.zeros(gas.n_species); c[idx] = r[1:n + 1]
        gas.TDX = r[0], float(c @ gas.molecular_weights), c / c.sum()
        ref[k] = gas.net_production_rates[idx]
    scale = np.abs(ref).max(axis=0)
    e = np.abs(rows[:, n + 1:] - ref) / np.where(scale > 0, scale, 1)
    order = np.argsort(-e.max(axis=0))[:4]
    print(f"{label}: {len(rows)} states, T {rows[:, 0].min():.0f}-{rows[:, 0].max():.0f} K; max difference / species' largest rate: "
          f"{e.max():.2e}, median over species {np.median(e.max(axis=0)):.2e}; worst: " + ", ".join(f"{names[i]} {e[:, i].max():.1e}" for i in order))
