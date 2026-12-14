"""A-063 C3 desk check: recompute the face vv profile of a run from its profiles.dat (raw face sums vf, vvf) with the current rule
(vv linear in y between faces, 0 at the walls) and with the proposed rule (v_rms linear in y, then squared), write both CSVs next to
the run's profile_face.csv (other columns copied), and print compare.py's errors for each. Usage: c3_rescore.py RUNDIR LY RE_TARGET REFDIR"""
import math, subprocess, sys
from pathlib import Path
run, ly, ret, ref = Path(sys.argv[1]), float(sys.argv[2]), sys.argv[3], sys.argv[4]
rows = [l.split() for l in (run / "profiles.dat").read_text().splitlines() if l.strip() and not l.startswith("#")]
y = [float(r[1]) for r in rows]; vf = [float(r[14]) for r in rows]; vvf = [float(r[15]) for r in rows]; yf = [float(r[16]) for r in rows]
Ny = len(rows); nodes = yf + [ly]
vvF = [vvf[j] - vf[j] ** 2 for j in range(Ny)] + [0.0]
def vvAt(j, rule):
    t = (y[j] - nodes[j]) / (nodes[j + 1] - nodes[j])
    if rule == "linear":
        return (1 - t) * vvF[j] + t * vvF[j + 1]
    a, b = math.sqrt(max(vvF[j], 0.0)), math.sqrt(max(vvF[j + 1], 0.0))
    return ((1 - t) * a + t * b) ** 2
src = (run / "profile_face.csv").read_text().splitlines()
hdr = [l for l in src if l.startswith("#") or l.startswith("y_over")]; data = [l for l in src if l and not l.startswith("#") and not l.startswith("y_over")]
out = {}
for rule in ("linear", "rmslin"):
    lines = list(hdr); dmax = 0.0
    for j, l in enumerate(data):
        c = l.split(",")
        vv = 0.5 * (vvAt(j, rule) + vvAt(Ny - 1 - j, rule))
        if rule == "linear":
            dmax = max(dmax, abs(vv - float(c[3])) / max(abs(float(c[3])), 1e-300))
        c[3] = f"{vv:.10e}"; lines.append(",".join(c))
    p = run / f"profile_face_c3-{rule}.csv"; p.write_text("\n".join(lines) + "\n")
    if rule == "linear":
        print(f"{run.name}: linear rule reproduces profile_face.csv vv to max rel {dmax:.1e}")
    r = subprocess.run([sys.executable, "-I", "cases/channel395/validate/compare.py", "--ref", ref, "--sim", str(p), "--label", rule,
                        "--re-target", ret], capture_output=True, text=True)
    out[rule] = {l.split()[0]: l.split()[1] for l in r.stdout.splitlines() if l.startswith("eps_")}
for k in out["linear"]:
    a, b = float(out["linear"][k]), float(out["rmslin"][k])
    print(f"  {k:<12} linear {a:.4f}  rms-linear {b:.4f}  change {b - a:+.4f}")
