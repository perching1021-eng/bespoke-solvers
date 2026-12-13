#!/usr/bin/env python3
"""O-001 flow-rate check (ledger §5 item, 'register or drop'): the tutorial's bulk Reynolds number against MKM's at Re_tau 392.24,
and the Re_tau the tutorial's flow rate implies. Analysis only. Usage (repo root): python3 results/o001flow/flowrate.py
Inputs: cases/channel395/openfoam/spec/constant/transportProperties (nu, Ubar), the MKM means (y/delta, U+), compare.py's reader.
Re_b = Ubar * 2 delta / nu (delta = 1, the half height); MKM: U_b+ = integral of U+ over y/delta in [0, 1] (trapezoid on MKM's
y grid), Re_b = 2 Re_tau U_b+. Implied Re_tau at the tutorial's Re_b: by Dean's correlation Re_tau = 0.175 Re_b^0.875 (Re_b on 2 delta),
used only as a ratio: Re_tau,tut = 392.24 (Re_b,tut / Re_b,MKM)^0.875 (an ESTIMATE)."""
import re, sys
from pathlib import Path
sys.path.insert(0, "cases/channel395/validate")
import compare as C  # noqa: E402
tp = Path("cases/channel395/openfoam/spec/constant/transportProperties").read_text()
nu = float(re.search(r"^nu\s+([0-9.eE+-]+);", tp, re.M).group(1)); ub = float(re.search(r"Ubar\s+\(([0-9.eE+-]+)", tp).group(1))
ref, _ = C.load_mkm(Path("cases/channel395/reference/data"))
y, up = ref["y"], ref["U+"]
ubp = sum(0.5 * (up[i] + up[i + 1]) * (y[i + 1] - y[i]) for i in range(len(y) - 1)) / (y[-1] - y[0])
RET = 392.24
reb_t, reb_m = ub * 2 / nu, 2 * RET * ubp
print(f"tutorial: nu {nu:g}, Ubar {ub:g} -> Re_b (2 delta) {reb_t:.0f}")
print(f"MKM: y/delta {y[0]:g}..{y[-1]:g} ({len(y)} points), U_b+ {ubp:.4f} -> Re_b {reb_m:.0f}")
print(f"tutorial / MKM flow rate: {reb_t / reb_m:.4f} ({100 * (reb_t / reb_m - 1):+.1f} %)")
print(f"implied Re_tau (Dean exponent 0.875, ESTIMATE): {RET * (reb_t / reb_m) ** 0.875:.1f}")
