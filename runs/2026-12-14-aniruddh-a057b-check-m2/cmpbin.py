#!/usr/bin/env python3
"""Compare two restart.bin files (4 raw FP64 fields u, v, w, p) value by value.

Reports, per field: words that differ in bits, how many of those are equal as numbers (only the sign of a zero differs),
how many are NaN in both, and the largest absolute difference among the rest. Usage: cmpbin.py A B
"""
import sys
from array import array


def load(path):
    a = array("d")
    with open(path, "rb") as f:
        a.frombytes(f.read())
    return a


a, b = load(sys.argv[1]), load(sys.argv[2])
if len(a) != len(b) or len(a) % 4:
    sys.exit(f"sizes differ or not 4 fields: {len(a)} vs {len(b)}")
n = len(a) // 4
ra, rb = memoryview(a).cast("B").cast("Q"), memoryview(b).cast("B").cast("Q")
out = []
for fi, name in enumerate("uvwp"):
    bits = zero_sign = nan = real = 0
    mx = 0.0
    for i in range(fi * n, (fi + 1) * n):
        if ra[i] == rb[i]:
            continue
        bits += 1
        x, y = a[i], b[i]
        if x != x and y != y:
            nan += 1
        elif x == y:
            zero_sign += 1
        else:
            real += 1
            mx = max(mx, abs(x - y))
    out.append(f"{name}: bit-diff {bits} (signed-zero only {zero_sign}, NaN both {nan}, value {real}, max |d| {mx:.3e})")
print(f"{n} cells; " + "; ".join(out))
