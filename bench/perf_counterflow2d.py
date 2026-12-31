#!/usr/bin/env python3
"""Times counterflow2d and OpenFOAM's tutorials over the full run and writes perf.json for bench/score_counterflow2d.py (ADR-0010). Standard library only.

  python3 bench/perf_counterflow2d.py --plan plan.json --out DIR [--between CMD]     OpenFOAM's environment must be loaded
  python3 bench/perf_counterflow2d.py --self-test

plan.json: {machine, cpus: [one per rank, first n used], end_time_s, pre_burn_s (default 60), solver: path of our binary, args: [config files and key=value for every run of ours],
            points: [{code: "ours", variant, ranks, repeats, args: [...]},
                     {code: "openfoam", variant, tutorial: "counterFlowFlame2D_GRI_TDAC", mesh: "200x80", ranks, repeats, set: ["system/controlDict:maxCo=0.2"],
                      app: absolute path of another program than the shipped reactingFoam, e.g. cases/counterflow2d/openfoam/native_reactingFoam.sh}],
            load_log: file of bench/hostload.py, on a machine that others use too; packages: [0], the ones we run on}
Every condition in perf.json is measured or read back, not declared:
  seconds      first to last step. Ours: the solver's own wall time without output. OpenFOAM: from its first "Time =" line to its last "ExecutionTime" line, by this script's clock
  load_before  busy cores over 5 s while nothing of ours runs, before the pre-burn. (The load average would still show our own last run.)
  aslr_off     read from /proc/self/personality under the same launcher
  throttled_ms how long the processor throttled during each run that counts (null: the machine does not say)
  output_off   no snapshot directory exists after the run
  changes      OpenFOAM's entries that differ from the shipped tutorial, found by comparing the dictionaries; another program is listed too, so it never counts as shipped
  commit, settings   printed by our solver
  discarded    runs that don't count, each with its time and the reason: disturbed by others (bench/hostload.py), or the processor throttled for more than 0.1 % of the run
Repeats go round the points in turn, so a slow drift of the machine hits both codes alike. --between runs before every run, e.g. a cool-down.
A run starts only when others keep less than one core busy. A run that doesn't count is repeated at the end of its round, up to three times the planned
number of runs in all; after that the point stays short of repeats, and the scorer refuses it.
A series that broke off (a crash, a reboot) goes on with --resume REASON, same plan and same DIR: the run it broke off in is listed under discarded with the reason and repeated at the end of its round.
"""
import argparse, contextlib, io, json, os, re, shutil, signal, subprocess, sys, tempfile, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hostload


def tokens(text):
    """(start, end) of words, quoted strings and brackets. A bracket directly after a word belongs to it, as in div(phi,U)."""
    i, n = 0, len(text)
    while i < n:
        c, j = text[i], i + 1
        if c.isspace():
            i = j; continue
        if c == '"':
            j = text.index('"', i + 1) + 1
        elif c not in "{};()":
            depth = 0
            while j < n and (text[j] not in "{};()\"" + (" \t\r\n" if depth == 0 else "") or text[j] == "(" or (text[j] == ")" and depth)):
                depth += (text[j] == "(") - (text[j] == ")"); j += 1
        yield i, j
        i = j


def scan(text):
    """[(path/of/entry, value, where the value starts, where it ends)] of an OpenFOAM dictionary."""
    text = re.sub(r"/\*.*?\*/|//[^\n]*", lambda m: " " * len(m[0]), text, flags=re.S)
    out, path, at, depth = [], [], [], 0
    words = lambda: [text[a:b] for a, b in at]
    for a, b in tokens(text):
        w = text[a:b]
        depth += (w == "(") - (w == ")")
        if depth == 0 and w == "{":
            path.append(" ".join(words())); at = []
        elif depth == 0 and w == "}":
            path.pop()
        elif depth == 0 and w == ";":
            if at:
                out.append(("/".join(path + words()[:1]), " ".join(words()[1:]), at[0][1], a))
            at = []
        else:
            at.append((a, b))
    return out


def entries(text):
    out = {}
    for k, v, _, _ in scan(text):
        out[k] = out[k] + " | " + v if k in out else v
    return out


def set_entry(text, entry, value):
    """The same text with one entry changed. (foamDictionary would rewrite the whole file, and nobody could see what changed.)"""
    hit = [(a, b) for k, _, a, b in scan(text) if k == entry]
    if len(hit) != 1:
        sys.exit(f"{len(hit)} entries named {entry}")
    return text[:hit[0][0]] + " " + value + text[hit[0][1]:]


def changes(shipped, case):
    """Entries of `case` that are not as in `shipped`: "file" or "file:entry"."""
    out = []
    names = {str(p.relative_to(d)) for d in (shipped, case) for sub in ("system", "constant", "0") for p in (d / sub).rglob("*") if p.is_file() and "polyMesh" not in p.parts}
    for n in sorted(names):
        a, b = shipped / n, case / n
        if not a.exists() or not b.exists():
            out.append(n); continue
        x, y = a.read_text(), b.read_text()
        if x == y:
            continue
        if n in ("system/blockMeshDict", "system/decomposeParDict"):
            out.append(n); continue
        x, y = entries(x), entries(y)
        out += [f"{n}:{k}" for k in sorted(x.keys() | y.keys()) if x.get(k) != y.get(k)]
    return out


def busy_cores(seconds=5):
    def sample():
        v = list(map(int, Path("/proc/stat").read_text().split("\n")[0].split()[1:9]))
        return sum(v), v[3] + v[4]
    a = sample(); time.sleep(seconds); b = sample()
    return round(os.cpu_count() * (1 - (b[1] - a[1]) / (b[0] - a[0])), 2)


def launcher(cpus, n):
    """Address randomisation off, one CPU per rank."""
    pin = 'c=(%s); exec taskset -c ${c[${OMPI_COMM_WORLD_RANK:-0}]} "$@"' % " ".join(map(str, cpus[:n]))
    return ["setarch", os.uname().machine, "-R"], ["bash", "-c", pin, "pin"]


def command(plan, n, cmd, serial=False):
    off, pin = launcher(plan["cpus"], n)
    return off + ([] if serial else ["mpirun", "--bind-to", "none", "-np", str(n)]) + pin + cmd


def run(cmd, log, cwd=None):
    """Runs cmd; returns its lines with the time each one arrived."""
    lines = []
    with open(log, "w") as f, subprocess.Popen(cmd, cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace") as p:
        for line in p.stdout:
            lines.append((time.monotonic(), line)); f.write(line)
    if p.returncode:
        sys.exit(f"exit code {p.returncode}: {log}")
    return lines


def prepare(plan, p, case):
    """The shipped tutorial with another mesh, decomposition and no output, plus the point's own changes."""
    shipped = Path(os.environ["WM_PROJECT_DIR"]) / "tutorials/combustion/reactingFoam/laminar" / p["tutorial"]          # entries in "set" are named file:path/of/entry
    shutil.copytree(shipped, case)
    env = {**os.environ, "PWD": str(case)}
    nx, ny = p["mesh"].split("x")
    f = case / "system/blockMeshDict"
    text = f.read_text()
    if text.count("(100 40 1)") != 1:
        sys.exit("blockMeshDict is not as expected")
    f.write_text(text.replace("(100 40 1)", f"({nx} {ny} 1)"))
    n = p["ranks"]
    py = max(d for d in range(1, n + 1) if n % d == 0 and d * d <= n)
    for s in ["system/controlDict:writeInterval=%g" % (10 * plan["end_time_s"])] + p.get("set", []):
        name, rest = s.split(":", 1); entry, value = rest.split("=", 1)
        (case / name).write_text(set_entry((case / name).read_text(), entry, value))
    subprocess.run(["blockMesh"], cwd=case, check=True, stdout=subprocess.DEVNULL, env=env)
    if n > 1:
        (case / "system/decomposeParDict").write_text("FoamFile { version 2.0; format ascii; class dictionary; object decomposeParDict; }\n"
                                                      f"numberOfSubdomains {n};\nmethod hierarchical;\ncoeffs {{ n ({n // py} {py} 1); }}\n")
        subprocess.run(["decomposePar"], cwd=case, check=True, stdout=subprocess.DEVNULL, env=env)
    return changes(shipped, case)


def times_of(d):
    return [x for x in d.iterdir() if x.is_dir() and re.fullmatch(r"[0-9.e-]+", x.name) and float(x.name) > 0]


def program(p):
    """What to run for an OpenFOAM point, and how it is listed under "changes"."""
    if "app" not in p:
        return "reactingFoam", []
    if not os.path.isabs(p["app"]) or not (os.path.isfile(p["app"]) and os.access(p["app"], os.X_OK)):
        sys.exit(f"app: not the absolute path of a program: {p['app']}")
    return p["app"], ["program:" + Path(p["app"]).name]


def openfoam(plan, p, out, tag):
    case = out / f"case-{tag}"
    app, other = program(p)
    ch = prepare(plan, p, case) + other
    n = p["ranks"]
    lines = run(command(plan, n, [app] + (["-parallel"] if n > 1 else []), serial=n == 1), out / f"{tag}.log", cwd=case)
    t = [(when, float(m[1])) for when, l in lines if (m := re.match(r"Time = (\S+)", l))]
    last = [when for when, l in lines if l.startswith("ExecutionTime =")][-1]
    written = times_of(case) + [x for r in case.glob("processor*") for x in times_of(r)]
    version = os.environ.get("WM_PROJECT_VERSION", "?")
    shutil.rmtree(case)
    return last - t[0][0], {"mesh": p["mesh"], "end_time_s": t[-1][1], "version": version, "changes": ch}, not written


def ours(plan, p, out, tag):
    n = p["ranks"]
    lines = run(command(plan, n, [plan["solver"], *plan["args"], *p.get("args", []), "out=none"]), out / f"{tag}.log")
    text = "".join(l for _, l in lines)
    s = json.loads(re.search(r"^SETTINGS (.*)$", text, re.M)[1])
    end = re.search(r"^END .* wall (\S+) s;.* output (\S+);", text, re.M)
    t = [float(x) for x in re.findall(r"^\d+ t (\S+) dt", text, re.M)]
    return float(end[1]) - float(end[2]), {"mesh": f"{s['nx']}x{s['ny']}", "end_time_s": t[-1], "commit": re.search(r"^COMMIT (\S+)$", text, re.M)[1], "settings": s}, s["out"] == "none"


def burner(cmd, seconds):
    """Runs cmd for this long and makes sure that nothing of it is left: mpirun can leave a rank behind when it is stopped."""
    mark = f"PERF_BURNER={os.getpid()}-{time.monotonic_ns()}"
    subprocess.run(["timeout", str(seconds), "env", mark] + cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(100):
        left = []
        for d in Path("/proc").glob("[0-9]*"):
            try:
                if mark.encode() in (d / "environ").read_bytes().split(b"\0"):
                    left.append(int(d.name))
            except OSError:                                   # gone, or not ours
                pass
        if not left:
            return
        for pid in left:
            try:
                os.kill(pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        time.sleep(0.05)
    sys.exit(f"the burner's processes {left} do not stop")


HEAT = 0.001                                              # a run is void if the processor throttled for more than this share of it


def throttled(cpus):
    """How long the processor has throttled since the boot [ms], for the packages of these CPUs; None if the machine does not say."""
    f = [Path(f"/sys/devices/system/cpu/cpu{c}/thermal_throttle/package_throttle_total_time_ms") for c in cpus]
    return max(int(x.read_text()) for x in f) if all(x.exists() for x in f) else None


def why_void(plan, start, end, heat):
    """Why a run does not count, or "". Looks at the machine only, never at the run's time."""
    hot = 0 if None in heat else (heat[1] - heat[0]) / 1000 / (end - start)
    why = [f"the processor throttled for {100 * hot:.2f} % of the run (limit {100 * HEAT:g} %)"] if hot > HEAT else []
    if plan.get("load_log"):
        for _ in range(60):                               # the log's line for the last minute comes when that minute is over
            rows = hostload.read(plan["load_log"])
            if rows and max(rows) >= end:
                break
            time.sleep(5)
        else:
            sys.exit("the load log has stopped")
        why.append(hostload.disturbed(rows, start, end, plan.get("packages", [0])))
    return "; ".join(filter(None, why))


def pick_up(plan, out, reason):
    """Where a series that broke off stands: (round, queue, tries, points, lost). `lost` holds the interrupted runs of points that have no complete run yet."""
    s = json.loads((out / "state.json").read_text())
    if s["plan"] != plan:
        sys.exit("the plan is not the one this series was started with")
    tries, points, lost = ({int(k): v for k, v in s[n].items()} for n in ("tries", "points", "lost"))
    queue, now = s["queue"], s["running"]
    if now:
        i = now["point"]
        (points[i]["discarded"] if i in points else lost.setdefault(i, [])).append({"seconds": 0.0, "started": now["started"], "why": f"interrupted, no time: {reason}"})
        queue.append(i)
    return s["round"], queue, tries, points, lost


def measure(plan, out, between, resume=None):
    for p in plan["points"]:
        program(p)                                        # a wrong path stops here and not hours later
    off, pin = launcher(plan["cpus"], 1)
    aslr_off = bool(int(subprocess.run(off + pin + ["cat", "/proc/self/personality"], capture_output=True, text=True, check=True).stdout, 16) & 0x0040000)
    first, left, tries, points, lost = pick_up(plan, out, resume) if resume else (0, None, {}, {}, {})
    burn = plan.get("pre_burn_s", 60)

    def save(running=None):                               # written beside and moved into place, so that a crash leaves the old one or the new one
        for name, x in (("perf.json", {"machine": plan["machine"], "points": list(points.values())}),
                        ("state.json", {"plan": plan, "round": k, "queue": queue, "tries": tries, "points": points, "lost": lost, "running": running})):
            (out / (name + ".new")).write_text(json.dumps(x, indent=1))
            os.replace(out / (name + ".new"), out / name)

    for k in range(first, max(p["repeats"] for p in plan["points"])):
        queue = left if left is not None else [i for i, p in enumerate(plan["points"]) if k < p["repeats"]]
        left = None
        while queue:
            i = queue.pop(0)
            p = plan["points"][i]
            tries[i] = tries.get(i, 0) + 1
            tag = f"{i:02d}-{p['code']}-{p['variant']}-{p['ranks']}-{tries[i] - 1}"
            if tries[i] > 3 * p["repeats"]:
                print(f"{tag}: not run, three times the planned runs are used up", flush=True)
                continue
            save({"point": i, "started": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime())})
            if between:
                subprocess.run(between, shell=True, check=True)
            while (load := busy_cores()) >= hostload.LIMITS["start"]:
                time.sleep(30)
            t0 = time.monotonic()
            burner(command(plan, p["ranks"], [plan["solver"], *plan["args"], "out=none", "snapshots=1000"]), burn)
            burnt = round(time.monotonic() - t0)
            heat, start = throttled(plan["cpus"][:p["ranks"]]), time.time()
            sec, facts, quiet = (ours if p["code"] == "ours" else openfoam)(plan, p, out, tag)
            heat = heat, throttled(plan["cpus"][:p["ranks"]])
            why = why_void(plan, start, time.time(), heat)
            ms = None if None in heat else heat[1] - heat[0]
            q = points.setdefault(i, {"code": p["code"], "variant": p["variant"], "ranks": p["ranks"], **facts, "seconds": [], "discarded": lost.pop(i, []), "conditions": {"aslr_off": aslr_off, "pre_burn_s": burn, "output_off": True, "load_before": [], "throttled_ms": []}})
            if any(q[a] != b for a, b in facts.items()):
                sys.exit(f"{tag}: this repeat did not run the same thing as the first one")
            c = q["conditions"]
            if why:
                q["discarded"].append({"seconds": round(sec, 3), "started": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime(start)), "why": why})
                queue.append(i)
            else:
                q["seconds"].append(round(sec, 3))
                c["load_before"].append(load); c["throttled_ms"].append(ms); c["output_off"] &= quiet
                if abs(burnt - burn) > 2:
                    c["pre_burn_s"] = burnt               # the burner stopped early or hung: the scorer will refuse the point
            save()
            print(f"{tag}: {sec:.2f} s, load before {load}, throttled {ms} ms" + (f"; does not count: {why}" if why else ""), flush=True)


def test_measure():
    """The order of the runs and what becomes of those that don't count, with made-up runs."""
    global ours, openfoam, burner, busy_cores, why_void, throttled
    real, order = (ours, openfoam, burner, busy_cores, why_void, throttled), []
    def fake(plan, p, out, tag):
        order.append(tag[:2] + tag[tag.rindex("-"):])
        return float(len(order)), {"mesh": "m"}, True
    voids = {2: "a", 4: "b", 5: "c"}                      # by the number of the run: point 1 once, point 0 twice in the second round
    try:
        ours = openfoam = fake
        burner, busy_cores = (lambda cmd, s: None), (lambda: 0.1)
        throttled = lambda cpus: 10 * len(order)          # each run throttles for 10 ms
        why_void = lambda *a: voids.get(len(order), "")
        plan = {"machine": "x", "cpus": [0], "pre_burn_s": 0, "solver": "s", "args": [], "points": [{"code": "ours", "variant": "v", "ranks": 1, "repeats": 2}, {"code": "openfoam", "variant": "w", "ranks": 1, "repeats": 2}]}
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            measure(plan, Path(d), None)
            a, b = json.loads((Path(d) / "perf.json").read_text())["points"]
        first = list(order)
        # The same series, broken off in its 1st, 3rd, 5th and 7th run and resumed: the same times count, and the interrupted runs are listed
        resumed = []
        for stop in (1, 3, 5, 7):
            order.clear()
            why_void = lambda *a: ""
            def broken(plan, p, out, tag):
                if len(order) == stop - 1 and not cut:
                    cut.append(tag); sys.exit("power cut")
                return fake(plan, p, out, tag)
            cut, ours, openfoam = [], broken, broken
            with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
                big = {**plan, "points": [{**p, "repeats": 4} for p in plan["points"]]}
                try:
                    measure(big, Path(d), None)
                except SystemExit:
                    pass
                measure(big, Path(d), None, "power cut")
                got = json.loads((Path(d) / "perf.json").read_text())["points"]
            resumed.append((sorted(x for q in got for x in q["seconds"]), [len(q["seconds"]) for q in got], [x["why"] for q in got for x in q["discarded"]]))
        ours = openfoam = fake
        order.clear()
        why_void = lambda *a: "always"
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            measure(plan, Path(d), None)
            c = json.loads((Path(d) / "perf.json").read_text())["points"][0]
    finally:
        ours, openfoam, burner, busy_cores, why_void, throttled = real
    return [n for n, got, right in [
        ("a void run is repeated at the end of its round", first, ["00-0", "01-0", "01-1", "00-1", "01-2", "00-2", "01-3"]),
        ("only the runs that count are timed", (a["seconds"], b["seconds"]), ([1.0, 6.0], [3.0, 7.0])),
        ("the throttle time of each run that counts", a["conditions"]["throttled_ms"], [10, 10]),
        ("a series that broke off and was resumed", resumed, [([float(x) for x in range(1, 9)], [4, 4], ["interrupted, no time: power cut"])] * 4),
        ("void runs are listed", ([x["seconds"] for x in a["discarded"]], [x["why"] for x in b["discarded"]]), ([4.0], ["a", "c"])),
        ("at most three times the planned runs", (len(order), c["seconds"], len(c["discarded"])), (12, [], 6)),
        ("throttling voids a run above 0.1 % of it; no news does not", [why_void({}, 0, 100, h) for h in ((5, 205), (5, 105), (5, 5), (None, None))], ["the processor throttled for 0.20 % of the run (limit 0.1 %)", "", "", ""])] if got != right]


def self_test():
    a = 'FoamFile { version 2.0; }\n// x 1;\ndivSchemes\n{\n  default none; /* y */\n  div(phi,U) Gauss linear;\n  div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear;\n  div(phi,K) Gauss upwind;\n  "div\\(.*\\)" Gauss { a 1; };\n}\nlist ( (0 1) { b 2; } );\n'
    got = entries(a)
    want = {"FoamFile/version": "2.0", "divSchemes/default": "none", "divSchemes/div(phi,U)": "Gauss linear", "divSchemes/div(((rho*nuEff)*dev2(T(grad(U)))))": "Gauss linear", "list": "( ( 0 1 ) { b 2 ; } )"}
    bad = [k for k, v in want.items() if got.get(k) != v]
    if entries(a.replace("none", "Gauss linear")) == got:
        bad.append("a changed entry is not seen")
    if [k for k in got if entries(a.replace("Gauss upwind", "Gauss linear")).get(k) != got[k]] != ["divSchemes/div(phi,K)"]:
        bad.append("a change is not put down to its own entry")
    if entries(a.replace("Gauss linear;", "Gauss  linear ;  // same")) != got:
        bad.append("white space or a comment counts as a change")
    b = set_entry(a, "divSchemes/div(phi,U)", "Gauss limitedLinearV 1")
    if [k for k in got if entries(b).get(k) != got[k]] != ["divSchemes/div(phi,U)"] or len(b) != len(a) + len("limitedLinearV 1") - len("linear"):
        bad.append("setting an entry touches more than that entry")
    burner(["bash", "-c", "setsid sleep 987 & sleep 988"], 0.5)    # a child in its own session survives the end of its parent
    if subprocess.run(["pgrep", "-fx", "sleep 98[78]"], capture_output=True).returncode == 0:
        bad.append("the burner leaves processes behind")
    if [program({}), program({"app": "/bin/sh"})] != [("reactingFoam", []), ("/bin/sh", ["program:sh"])]:
        bad.append("another program than the shipped one is not listed")
    for wrong in ("sh", "/bin", "/does/not/exist"):
        try:
            program({"app": wrong}); bad.append(f"app {wrong} is accepted")
        except SystemExit:
            pass
    bad += test_measure()
    print("self-test: " + ("ok" if not bad else f"wrong: {bad}\n{got}"))
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plan", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--between")
    ap.add_argument("--resume", metavar="REASON", help="go on with a series that broke off, and why it did")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if not a.plan or not a.out:
        ap.error("--plan and --out, or --self-test")
    if not a.resume:
        a.out.mkdir(parents=True)
    measure(json.loads(a.plan.read_text()), a.out.resolve(), a.between, a.resume)
    return 0


if __name__ == "__main__":
    sys.exit(main())
