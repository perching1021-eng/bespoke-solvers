#!/usr/bin/env python3
"""Per-time-step MPI call counts from two runs of different length.

Usage: python3 mpicount_diff.py SHORT_DIR LONG_DIR STEPS_SHORT STEPS_LONG

Each DIR holds mpicount.<rank>.tsv files from one run (same case, same rank count).
Setup, mesh reading and the final write are identical in both runs, so
(long - short) / (steps_long - steps_short) is the exact per-step traffic.
Prints per-step counts (mean and max over ranks) and the share of time spent
blocked in each call.
"""
import csv
import glob
import os
import sys


def load(d):
    ranks = {}
    for p in glob.glob(os.path.join(d, "mpicount.*.tsv")):
        r = int(p.rsplit(".", 2)[-2])
        with open(p) as f:
            ranks[r] = {row["call"]: (int(row["count"]), int(row["bytes"]), float(row["seconds"]))
                        for row in csv.DictReader(f, delimiter="\t")}
    if not ranks:
        sys.exit(f"no mpicount.*.tsv in {d}")
    return ranks


def main():
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    a, b = load(sys.argv[1]), load(sys.argv[2])
    ds = int(sys.argv[4]) - int(sys.argv[3])
    if set(a) != set(b):
        sys.exit("rank counts differ between the two runs")
    calls = list(next(iter(a.values())))
    print(f"ranks: {len(a)}   steps differenced: {ds}\n")
    print(f"{'call':<11}{'per step (mean)':>16}{'per step (max)':>16}{'bytes/step (mean)':>19}{'blocked s/step (max)':>22}")
    for c in calls:
        per = [(b[r][c][0] - a[r][c][0]) / ds for r in a]
        byt = [(b[r][c][1] - a[r][c][1]) / ds for r in a]
        sec = [(b[r][c][2] - a[r][c][2]) / ds for r in a]
        if max(per) == 0 and max(sec) == 0:
            continue
        print(f"{c:<11}{sum(per)/len(per):>16.1f}{max(per):>16.1f}{sum(byt)/len(byt):>19.0f}{max(sec):>22.5f}")
    print("\nGlobal reductions per step = Allreduce (+ Iallreduce, Reduce, Bcast, Allgather, Barrier).")
    print("Halo traffic per step       = Isend/Irecv (+ Send/Recv). See notes/05 for the latency model.")


if __name__ == "__main__":
    main()
