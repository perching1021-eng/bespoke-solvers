#!/usr/bin/env python3
"""Times counterflow2d and OpenFOAM's tutorials over the full run and writes perf.json for bench/score_counterflow2d.py (ADR-0010). Standard library only.

  python3 bench/perf_counterflow2d.py --plan plan.json --out DIR [--between CMD]     OpenFOAM's environment must be loaded
  python3 bench/perf_counterflow2d.py --self-test

plan.json: {machine, cpus: [one per rank, first n used], end_time_s, pre_burn_s (default 60), solver: path of our binary, args: [config files and key=value for every run of ours],
            points: [{code: "ours", variant, ranks, repeats, args: [...]},
                     {code: "openfoam", variant, tutorial: "counterFlowFlame2D_GRI_TDAC", mesh: "200x80", ranks, repeats, set: ["system/controlDict:maxCo=0.2"]}]}
Every condition in perf.json is measured or read back, not declared:
  seconds      first to last step. Ours: the solver's own wall time without output. OpenFOAM: from its first "Time =" line to its last "ExecutionTime" line, by this script's clock
  load_before  busy cores over 5 s while nothing of ours runs, before the pre-burn. (The load average would still show our own last run.)
  aslr_off     read from /proc/self/personality under the same launcher
  output_off   no snapshot directory exists after the run
  changes      OpenFOAM's entries that differ from the shipped tutorial, found by comparing the dictionaries
  commit, settings   printed by our solver
Repeats go round the points in turn, so a slow drift of the machine hits both codes alike. --between runs before every run, e.g. a cool-down.
"""
import argparse, json, os, re, shutil, signal, subprocess, sys, time
from pathlib import Path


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


def openfoam(plan, p, out, tag):
    case = out / f"case-{tag}"
    ch = prepare(plan, p, case)
    n = p["ranks"]
    lines = run(command(plan, n, ["reactingFoam"] + (["-parallel"] if n > 1 else []), serial=n == 1), out / f"{tag}.log", cwd=case)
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


def measure(plan, out, between):
    off, pin = launcher(plan["cpus"], 1)
    aslr_off = bool(int(subprocess.run(off + pin + ["cat", "/proc/self/personality"], capture_output=True, text=True, check=True).stdout, 16) & 0x0040000)
    points, burn = {}, plan.get("pre_burn_s", 60)
    for k in range(max(p["repeats"] for p in plan["points"])):
        for i, p in enumerate(plan["points"]):
            if k >= p["repeats"]:
                continue
            tag = f"{i:02d}-{p['code']}-{p['variant']}-{p['ranks']}-{k}"
            if between:
                subprocess.run(between, shell=True, check=True)
            load = busy_cores()
            t0 = time.monotonic()
            burner(command(plan, p["ranks"], [plan["solver"], *plan["args"], "out=none", "snapshots=1000"]), burn)
            burnt = round(time.monotonic() - t0)
            sec, facts, quiet = (ours if p["code"] == "ours" else openfoam)(plan, p, out, tag)
            q = points.setdefault(i, {"code": p["code"], "variant": p["variant"], "ranks": p["ranks"], **facts, "seconds": [], "conditions": {"aslr_off": aslr_off, "pre_burn_s": burn, "output_off": True, "load_before": []}})
            if any(q[a] != b for a, b in facts.items()):
                sys.exit(f"{tag}: this repeat did not run the same thing as the first one")
            q["seconds"].append(round(sec, 3))
            c = q["conditions"]
            c["load_before"].append(load); c["output_off"] &= quiet
            if abs(burnt - burn) > 2:
                c["pre_burn_s"] = burnt                   # the burner stopped early or hung: the scorer will refuse the point
            (out / "perf.json").write_text(json.dumps({"machine": plan["machine"], "points": list(points.values())}, indent=1))
            print(f"{tag}: {sec:.2f} s, load before {load}", flush=True)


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
    print("self-test: " + ("ok" if not bad else f"wrong: {bad}\n{got}"))
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plan", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--between")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if not a.plan or not a.out:
        ap.error("--plan and --out, or --self-test")
    a.out.mkdir(parents=True)
    measure(json.loads(a.plan.read_text()), a.out.resolve(), a.between)
    return 0


if __name__ == "__main__":
    sys.exit(main())
