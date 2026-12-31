#!/usr/bin/env python3
"""Difference of two of our runs in every gated quantity, measured as accuracy.py does: python3 diff.py [gri] A B  (B: the one it is measured against)."""
import sys
from pathlib import Path
import accuracy as A
def compare(a, b, times=("0.1", "0.2", "0.3", "0.5"), gri=False):
    names = ["T", "Ux", "Uy", "CH4", "O2", "CO2", "H2O"] + (["CO", "OH"] if gri else [])
    out = {}
    for t in times:
        x, y = (A.state([Path(p)], t, names) for p in (a, b))
        if x and y:
            out[t] = A.errors(x, y)[0]
    return out
if __name__ == "__main__":
    gri = sys.argv[1] == "gri"
    a, b = sys.argv[-2:]
    r = compare(f"runs/{a}/out", f"runs/{b}/out", gri=gri)
    q = list(next(iter(r.values())))
    print(f"{a} against {b}\n| t [s] | " + " | ".join(q) + " |\n|" + "---|" * (len(q) + 1))
    for t, e in r.items():
        print(f"| {t} | " + " | ".join(f"{e[k]:.1e}" for k in q) + " |")
