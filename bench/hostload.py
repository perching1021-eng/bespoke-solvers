#!/usr/bin/env python3
"""Load of a shared machine: log it, and say which timed runs somebody else disturbed (rules of docs/reports/counterflow2d-timing-preregistration.md).
Standard library, Linux only. The log holds no names of users or processes.

  python3 bench/hostload.py log FILE [P]        one line a minute until a file STOP appears next to FILE (or for 21 days). P (default 0) is the package our
                                                runs are pinned to: a run that starts and ends within a minute can only be put down to us by this
  python3 bench/hostload.py hours FILE [H]      per hour of the day, shifted by H hours from UTC: how often the machine is quiet
  python3 bench/hostload.py check FILE [P]      how often runs of 1 min to 5 h could start, and how many of them would count as disturbed
  python3 bench/hostload.py --self-test

A line of the log: time (UTC, end of the minute), load average over 1, 5 and 15 min, then for each package the busy hardware threads: ours, others.
"""
import calendar, os, statistics, sys, time
from pathlib import Path

LIMITS = {"start": 1.0,        # a run starts only if others keep fewer cores than this busy on the whole machine
          "mean_own": 0.2,     # disturbed: others' threads on our package, averaged over the run
          "mean_other": 4.0,   #            and on the other package
          "minute_own": 2.0,   #            or others above this on our package ...
          "minutes": 0.01}     #            ... in more than this share of the run's minutes (so in any minute of a run under 100 minutes)


def log(out, home=0):
    tick, me, pkg = os.sysconf("SC_CLK_TCK"), os.getuid(), {}
    for d in Path("/sys/devices/system/cpu").glob("cpu[0-9]*"):
        f = d / "topology/physical_package_id"
        if f.exists():
            pkg[int(d.name[3:])] = int(f.read_text())
    packages = sorted(set(pkg.values()))

    def busy():
        b = dict.fromkeys(packages, 0)
        for w in map(str.split, open("/proc/stat")):
            if w[0][:3] == "cpu" and w[0] != "cpu":
                b[pkg[int(w[0][3:])]] += sum(map(int, w[1:4])) + sum(map(int, w[6:9]))
        return b

    def ours():
        r = {}
        for p in Path("/proc").glob("[0-9]*"):
            try:
                if p.stat().st_uid == me:
                    for t in (p / "task").iterdir():
                        w = (t / "stat").read_text().rsplit(")", 1)[1].split()
                        r[t.name] = (int(w[11]) + int(w[12]), pkg[int(w[36])])
            except OSError:                               # gone meanwhile
                pass
        return r

    def total():                                          # all our CPU time [s], processes that came and went included
        return int(open(f"/sys/fs/cgroup/user.slice/user-{me}.slice/cpu.stat").readline().split()[1]) / 1e6

    end, before = time.time() + 21 * 86400, (busy(), ours(), total(), time.time())
    while time.time() < end and not (Path(out).resolve().parent / "STOP").exists():
        time.sleep(60 - time.time() % 60)
        now = busy(), ours(), total(), time.time()
        mine = dict.fromkeys(packages, 0)
        for k, (c, q) in now[1].items():
            mine[q] += max(0, c - before[1].get(k, (0, q))[0])
        mine[home] += max(0, (now[2] - before[2]) * tick - sum(mine.values()))   # what came and went in between
        s = (now[3] - before[3]) * tick
        with open(out, "a") as f:
            f.write(time.strftime("%Y-%m-%dT%H:%M ", time.gmtime(now[3])) + " ".join("%.2f" % x for x in os.getloadavg())
                    + "".join("  %.2f %.2f" % (mine[q] / s, max(0, now[0][q] - before[0][q] - mine[q]) / s) for q in packages) + "\n")
        before = now


def read(path):
    """{end of the minute [s since 1970]: [others' threads on each package]}"""
    rows = {}
    for w in map(str.split, Path(path).read_text().splitlines()):
        if len(w) >= 6 and len(w) % 2 == 0:
            rows[calendar.timegm(time.strptime(w[0], "%Y-%m-%dT%H:%M"))] = [float(x) for x in w[5::2]]
    return rows


def disturbed(rows, start, end, own=(0,)):
    """Why the run from start to end [s since 1970] does not count, or "" if it does. own: the packages the run uses."""
    ends = range(int(start // 60 + 1) * 60, int(-(-end // 60)) * 60 + 1, 60)      # the minutes that the run touches, by their ends
    missing = [t for t in ends if t not in rows]
    if missing:
        return f"the load log lacks {len(missing)} of {len(ends)} minutes"
    share = [min(end, t) - max(start, t - 60) for t in ends]
    why = []
    for q in range(len(rows[ends[0]])):
        mean = sum(s * rows[t][q] for s, t in zip(share, ends)) / sum(share)
        limit = LIMITS["mean_own" if q in own else "mean_other"]
        if mean > limit:
            why.append(f"others used {mean:.2f} threads on package {q} (limit {limit:g})")
        high = sum(rows[t][q] > LIMITS["minute_own"] for t in ends)
        if q in own and high > LIMITS["minutes"] * len(ends):
            why.append(f"others used more than {LIMITS['minute_own']:g} threads on package {q} in {high} of {len(ends)} minutes")
    return "; ".join(why)


def hours(rows, shift):
    print(f"hour (UTC{shift:+g})  minutes  others < {LIMITS['start']:g} core  median  90 %  largest")
    by = {}
    for t, x in rows.items():
        by.setdefault(int((t - 60 + shift * 3600) // 3600 % 24), []).append(sum(x))
    for h in sorted(by):
        x = sorted(by[h])
        print(f"  {h:02d}         {len(x):6d}   {100 * sum(v < LIMITS['start'] for v in x) / len(x):8.0f} %       {statistics.median(x):5.2f}  {x[int(0.9 * (len(x) - 1))]:5.2f}  {x[-1]:5.2f}")


def check(rows, own=(0,)):
    print("length [min]  starts tried  could start  of these disturbed")
    for n in (1, 5, 20, 60, 180, 300):
        tried = [t for t in rows if all(t + 60 * k in rows for k in range(n + 1))]
        free = [t for t in tried if sum(rows[t]) < LIMITS["start"]]
        hit = [t for t in free if disturbed(rows, t, t + 60 * n, own)]
        print(f"  {n:6d}      {len(tried):8d}     {len(free):8d}     {len(hit):6d}" + (f" ({100 * len(hit) / len(free):.0f} %)" if free else ""))


def self_test():
    quiet = {60 * k: [0.0, 0.0] for k in range(1, 400)}
    def rows(**k):                                         # a5=3: others use 3 threads on package 0 in minute 5; b: on package 1
        r = {t: list(x) for t, x in quiet.items()}
        for n, v in k.items():
            r[60 * int(n[1:])]["ab".index(n[0])] = v
        return r
    cases = [("a quiet run counts", disturbed(quiet, 100, 2000) == "", True),
             ("2.1 threads on our package in one minute of a short run", "in 1 of 10 minutes" in disturbed(rows(a5=2.1), 0, 600), True),
             ("the same on the other package", disturbed(rows(b5=2.1), 0, 600) == "", True),
             ("the same just before the run", disturbed(rows(a5=2.1), 300, 900) == "", True),
             ("one such minute in 200", disturbed(rows(a5=2.1), 0, 12000) == "", True),
             ("three such minutes in 200", disturbed(rows(a5=2.1, a6=2.1, a7=2.1), 0, 12000) != "", True),
             ("the mean counts a minute by the part that the run uses", ("0.20" in disturbed(rows(a1=1.2), 50, 110), disturbed(rows(a1=1.2), 50, 110)), (False, "")),
             ("the mean on our package", "0.25 threads on package 0" in disturbed(rows(a1=1.0), 0, 240), True),
             ("the mean on the other package", "4.50 threads on package 1" in disturbed(rows(b1=9.0), 0, 120), True),
             ("a run on both packages", disturbed(rows(b5=2.1), 0, 600, own=(0, 1)) != "", True),
             ("a gap in the log", "lacks 1 of 10" in disturbed({t: x for t, x in quiet.items() if t != 300}, 0, 600), True)]
    bad = [f"{n}: {got}" for n, got, right in cases if got != right]
    print(f"self-test: {len(cases) - len(bad)} of {len(cases)} cases right" + "".join(f"\n  wrong: {b}" for b in bad))
    return 1 if bad else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--self-test"]:
        sys.exit(self_test())
    if len(a) in (2, 3) and a[0] == "log":
        log(a[1], int(a[2]) if len(a) == 3 else 0)
    elif len(a) in (2, 3) and a[0] == "hours":
        hours(read(a[1]), float(a[2]) if len(a) == 3 else 0)
    elif len(a) in (2, 3) and a[0] == "check":
        check(read(a[1]), (int(a[2]),) if len(a) == 3 else (0,))
    else:
        sys.exit(__doc__)
