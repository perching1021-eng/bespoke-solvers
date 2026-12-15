#!/usr/bin/env python3
"""Co-tenant load during one timed run, from two /proc/stat snapshots (A-068: host6 is shared with other users; orch requires every
record to name their load). Called by bench/sample_run.sh after the run. Stdlib only, any Linux node.

  cotenant.py STAT0 STAT1 SAMPLES SAMPLER_CPU

STAT0/STAT1 hold the per-CPU 'cpuN' lines of /proc/stat before and after the run; SAMPLES is the run's samples.txt, whose 'cpus' field
lists the CPUs the run's processes were seen on. Prints one line: the busy CPUs (sum of each CPU's busy fraction over the run) on
  own        the CPUs the run's processes were seen on (about np when every rank is busy; a rank bound to a whole core may be seen on
             both of its hyperthreads, and then both count as own)
  siblings   the other hyperthreads of those cores: work there shares the run's physical cores
  pkg_rest   every other CPU of the packages the run used: work there shares their memory bandwidth and last-level cache
  other_pkg  the CPUs of the other packages
  other_on_own  the fraction of samples in which at least one runnable thread of another user sat on the run's own CPUs (the
             samples' 'others_on_own' field; na from an older sampler). Busy time on own CPUs cannot show this: it reads ~1 per CPU
             whoever used it
The sampler's own CPU is left out of every group. Busy means any process of any user plus the kernel (mpirun's daemon included), so
an idle node reads a few hundredths, not zero. If the sampler's CPU is one of the run's own CPUs or their hyperthread siblings, a
second line says 'cotenant: WARNING sampler on own/sibling cpu N': the sampler then shared a physical core with a rank (set
SAMPLE_CPU to a free core)."""
import sys
from pathlib import Path


def snap(path):
    d = {}
    for line in Path(path).read_text().splitlines():
        w = line.split()
        if not w or not w[0].startswith("cpu") or not w[0][3:].isdigit():
            continue
        v = [int(x) for x in w[1:9]] + [0] * (8 - len(w[1:9]))   # user nice system idle iowait irq softirq steal
        d[int(w[0][3:])] = (sum(v) - v[3] - v[4], sum(v))
    return d


def cpulist(s):
    out = set()
    for part in s.strip().split(","):
        if part:
            a, _, b = part.partition("-")
            out.update(range(int(a), int(b or a) + 1))
    return out


def topo(c, name):
    return (Path(f"/sys/devices/system/cpu/cpu{c}/topology") / name).read_text().strip()


def main():
    s0, s1, samples, scpu = snap(sys.argv[1]), snap(sys.argv[2]), Path(sys.argv[3]), int(sys.argv[4])
    own, oo = set(), []
    for line in samples.read_text().splitlines():
        w = line.split()
        if "cpus" in w[:-1] and w[w.index("cpus") + 1] != "na":
            own |= cpulist(w[w.index("cpus") + 1])
            if "others_on_own" in w[:-1] and w[w.index("others_on_own") + 1].isdigit():
                oo.append(int(w[w.index("others_on_own") + 1]))
    cpus = set(s0) & set(s1)
    if not own:
        print("cotenant: n/a (no run process was sampled)")
        return
    sib = set().union(*(cpulist(topo(c, "thread_siblings_list")) for c in own)) - own
    pkgs = {topo(c, "physical_package_id") for c in own}
    rest = {c for c in cpus if topo(c, "physical_package_id") in pkgs} - own - sib
    other = cpus - own - sib - rest

    def busy(group):
        b = 0.0
        for c in group - {scpu}:
            db, dt = s1[c][0] - s0[c][0], s1[c][1] - s0[c][1]
            b += db / dt if dt > 0 else 0.0
        return b

    f_oo = f"{sum(1 for n in oo if n > 0) / len(oo):.2f}" if oo else "na"
    print(f"cotenant: busy_cpus own {busy(own):.2f} siblings {busy(sib):.2f} pkg_rest {busy(rest):.2f} other_pkg {busy(other):.2f}"
          f" other_on_own {f_oo} (own cpus {','.join(map(str, sorted(own)))}; packages {','.join(sorted(pkgs))}; sampler cpu {scpu} left out;"
          f" any user and the kernel)")
    if scpu in own | sib:
        print(f"cotenant: WARNING sampler on own/sibling cpu {scpu}")


if __name__ == "__main__":
    main()
