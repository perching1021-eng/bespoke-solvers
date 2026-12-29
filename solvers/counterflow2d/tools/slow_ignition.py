#!/usr/bin/env python3
"""Does keeping chemical rates delay a slow ignition? The only test that can see it (task A-076).

Cold methane (293 K) flows against hot air, the domain starts full of the hot air, and the mixing layer lights by itself after a delay.
Transport moves the cells while their chemistry is still slow: that is where a rule for skipping chemistry can go wrong. A uniform gas cannot show
it, because there only the chemistry moves a cell. The tutorial flame cannot either: it starts at 2000 K and lights at once.

For each air temperature: one run that integrates every cell in every step, one with the configuration as it is (plus --set). Compared is the time at
which the hottest cell is 400 K above the air. Exit code 1 if it moves by more than --limit.

  slow_ignition.py BINARY REACTIONS THERMO [--air 1200 1300 1400] [--jobs 4] [--set keep_cold=16 cold=1000]     (1 min 40 s on 4 cores)

Expected, 100x40, config/gri.ini with keep_rate 1, keep_cold 16, cold 800 (record final-set-accuracy):
  air 1400 K  lights at 4.123 ms, change +1.7e-4      air 1250 K  16.724 ms, +1.1e-5
  air 1300 K            9.971 ms,        +7.9e-6      air 1200 K  29.872 ms, +6.2e-6
A rule that fails (record a076-cold-cells): keep 16 times longer while the chemistry made up less than 0.1 tolerance; +7.7e-4, +4.6e-3 and +9.5e-3 at 1400, 1300, 1200 K.
Another fuel, or another value of `cold`, needs this test again. Air at 1100 K does not light within 0.12 s.
"""
import argparse, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

END = {1200: 0.032, 1250: 0.022, 1300: 0.0115, 1400: 0.0055}   # s; a little after the ignition
EVERY = ["keep_rate=0", "keep_cold=1"]

def ignition(args, air, extra):
    config = Path(__file__).resolve().parent.parent / "config"
    cmd = [args.binary, config / "one-reaction.ini", config / "gri.ini", f"reactions={args.reactions}", f"thermo={args.thermo}", "fuel=CH4 1",
           "outlet=O2 0.23 N2 0.77", f"air_temperature={air}", f"outlet_temperature={air}", f"t_start={air}", f"snapshots={END[air]}", "report_every=1", *extra]
    out = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, stdin=subprocess.DEVNULL)
    if out.returncode:
        sys.exit(f"air {air} K {extra}: exit code {out.returncode}\n{out.stdout[-500:]}{out.stderr[-500:]}")
    p = [(float(t), float(T)) for t, T in re.findall(r"^\d+ t (\S+) dt \S+ Tmax (\S+)", out.stdout, re.M)]
    for (a, x), (b, y) in zip(p, p[1:]):
        if x < air + 400 <= y:
            return a + (b - a) * (air + 400 - x) / (y - x), float(re.search(r"cells integrated (\S+) %", out.stdout)[1])
    sys.exit(f"air {air} K {extra}: did not light within {END[air]} s")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("binary")
    ap.add_argument("reactions")
    ap.add_argument("thermo")
    ap.add_argument("--air", type=int, nargs="+", default=sorted(END), choices=sorted(END))
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--set", nargs="*", default=[], help="settings for the second run")
    ap.add_argument("--limit", type=float, default=1e-3)
    args = ap.parse_args()
    with ThreadPoolExecutor(args.jobs) as pool:
        runs = {(air, k): pool.submit(ignition, args, air, e) for air in args.air for k, e in (("every", EVERY), ("kept", args.set))}
    bad = False
    for air in args.air:
        (t0, _), (t1, share) = runs[air, "every"].result(), runs[air, "kept"].result()
        bad |= abs(t1 / t0 - 1) > args.limit
        print(f"air {air} K: lights at {1e3 * t0:.3f} ms, change {t1 / t0 - 1:+.1e} with {share} % of the cells integrated{'  TOO LARGE' if abs(t1 / t0 - 1) > args.limit else ''}")
    sys.exit(bad)
