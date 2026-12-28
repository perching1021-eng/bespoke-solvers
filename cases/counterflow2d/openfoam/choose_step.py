#!/usr/bin/env python3
"""Chooses maxCo for a reference on 400x160 from short runs with the chemistry off (O-022). Our solver plays no part in it. Standard library only.

  choose_step.py --time 0.01 0.2=DIR 0.1=DIR 0.05=DIR 0.025=DIR      runs that differ in maxCo only, each half the one before

The choice is the largest maxCo that is symmetric about the midline to 1 K and that agrees with the next smaller one: the mean of 293/T to 1 %, and T to 3e-3 (rms over its range on 100x40, without the 4 mm at each outlet, where gas flows
back in and nothing converges). Fixed on 29 Dec 2026, before any run at 0.2 m/s; at 0.1 m/s it gives 0.1, as chosen by hand before (record o022-gri-400x160-start).
"""
import argparse, re, sys
from pathlib import Path

ASYMMETRY_K, MEAN, FIELD = 1., 0.01, 3e-3


def read(run, time):
    nx, ny = map(int, re.search(r"\((\d+) (\d+) 1\)", (run / "system/blockMeshDict").read_text()).groups())
    t = (run / time / "T").read_text(); i = t.index("(\n", t.index("internalField")) + 2
    T = [float(x) for x in t[i:t.index("\n)", i)].split()]
    if len(T) != nx * ny:
        sys.exit(f"{run}/{time}: {len(T)} values, not {nx} x {ny}")
    return T, nx, ny


def state(T, nx, ny):
    asym = max(abs(T[j * nx + i] - T[(ny - 1 - j) * nx + i]) for j in range(ny // 2) for i in range(nx))
    a, b = nx // 100, ny // 40
    inner = [sum(T[(j * b + q) * nx + i * a + p] for q in range(b) for p in range(a)) / (a * b) for j in range(8, 32) for i in range(100)]   # 40 rows over 20 mm
    return asym, sum(293 / x for x in T) / len(T), inner, max(T) - min(T)


def choose(states):
    """states: [(maxCo, (asymmetry, mean, inner T, range))], largest maxCo first. Returns the choice (None: no run qualifies) and a line per run."""
    choice, lines = None, []
    for k, (co, (asym, mean, T, _)) in enumerate(states):
        if k + 1 == len(states):
            lines.append(f"maxCo {co:g}: asymmetry {asym:.2g} K, mean {mean:.4f}; nothing finer to compare with"); break
        _, m2, T2, r2 = states[k + 1][1]
        d, f = abs(mean - m2) / m2, (sum((x - y) ** 2 for x, y in zip(T, T2)) / len(T)) ** 0.5 / r2
        ok = asym < ASYMMETRY_K and d < MEAN and f < FIELD
        choice = co if ok and choice is None else choice
        lines.append(f"maxCo {co:g}: asymmetry {asym:.2g} K, mean {mean:.4f}; against {states[k + 1][0]:g}: mean {100 * d:.2f} %, T {f:.1e}   {'qualifies' if ok else 'no'}")
    return choice, lines


def self_test():
    s = lambda asym, mean, x: (asym, mean, [300 + x, 1300. + x], 1000.)
    good = [(0.2, s(61, .33, 60)), (0.1, s(.01, .3055, 1)), (0.05, s(.004, .307, 0)), (0.025, s(13, .3037, 2))]
    flat = lambda f: state([f(i, j) for j in range(80) for i in range(200)], 200, 80)
    cases = [("the unstable step is refused", choose(good)[0], 0.1), ("two stable steps: the larger", choose([(0.2, s(.1, .306, 1))] + good[1:])[0], 0.2),
             ("agreement alone is not enough", choose([(0.2, s(2, .3055, 1))] + good[1:])[0], 0.1), ("no run qualifies", choose([good[0], good[3]])[0], None),
             ("a symmetric field", round(flat(lambda i, j: 300. + min(j, 79 - j))[0], 9), 0.), ("one side 5 K warmer", flat(lambda i, j: 300. + 5 * (j > 39))[0], 5.),
             ("the outlets do not count", len(set(flat(lambda i, j: 300. if 16 <= j < 64 else 900.)[2])), 1)]
    bad = [f"{n}: {g}" for n, g, w in cases if g != w]
    print(f"self-test: {len(cases) - len(bad)} of {len(cases)} cases right" + "".join(f"\n  wrong: {b}" for b in bad))
    return 1 if bad else 0


def main():
    if sys.argv[1:] == ["--self-test"]:
        return self_test()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--time", default="0.01")
    ap.add_argument("runs", nargs="+")
    a = ap.parse_args()
    runs = [(float(r.split("=", 1)[0]), Path(r.split("=", 1)[1])) for r in a.runs]
    if len(runs) < 2 or any(abs(x[0] / y[0] - 2) > 1e-9 for x, y in zip(runs, runs[1:])):
        ap.error("give at least two runs, each with half the maxCo of the one before")
    for co, d in runs:
        found = float(re.search(r"^maxCo\s+([^;]+);", (d / "system/controlDict").read_text(), re.M)[1])
        if found != co:
            sys.exit(f"{d}: maxCo is {found}, not {co}")
    choice, lines = choose([(co, state(*read(d, a.time))) for co, d in runs])
    print("\n".join(lines) + f"\nCHOICE: {'none, a smaller step is needed' if choice is None else f'maxCo {choice:g}'}")
    return 0 if choice else 1


if __name__ == "__main__":
    sys.exit(main())
