# runs series.py through the real harness with made-up runs: order, binaries, settings files
import sys, os, json, types
from pathlib import Path
O=Path("/Users/claude/bespoke-solvers/results/o039"); sys.path[:0]=[str(O/"plan"),str(O/"src/bench")]
import perf_counterflow2d as pf, series
os.environ["WM_PROJECT_DIR"]="/openfoam"
S=Path(sys.argv[1]); calls=[]
for b in series.STACK+series.CHEM:
    f=S/"builds/build"/b/"counterflow2d"; f.parent.mkdir(parents=True,exist_ok=True); f.write_text(""); f.chmod(0o755)
(S/"setup.json").write_text(json.dumps({"machine":"x","cpus":list(range(8)),"packages":[1]}))
def fake(plan,p,out,tag):
    calls.append((tag,plan["solver"].split("builds/")[1],[Path(x.split("=")[-1]).name if "/" in x else x for x in plan["args"]], plan["args"][0].split("builds/")[1].split("/")[0])); return 10+len(calls)*1e-3,{"mesh":"200x80"},True
pf.ours=fake; pf.burner=lambda c,s:None; pf.busy_cores=lambda:0.; pf.throttled=lambda c:0; pf.why_void=lambda *a:""
pf.launcher=lambda c,n:(["echo","40000"],[]) if n==1 else ([],[])
real=pf.subprocess.run
pf.subprocess.run=lambda *a,**k: types.SimpleNamespace(stdout="0040000") if "personality" in str(a[0]) else real(*a,**k)
for s,ch,only in (("A",None,None),("B",None,None),("C","c32w",None),("A",None,"gri-8")):
    calls.clear(); pf.ours=fake; out=S/f"out{s}{only or ''}"
    series.run(types.SimpleNamespace(series=s,chosen=ch,only=only,bench=O/"src/bench",dir=S/"builds",out=out,setup=S/"setup.json",between=None))
    print("==",s,only,len(calls),"runs"); [print(*c) for c in calls[:4 if s!="C" else 8]]; print("   ...",*calls[-1][:2])
    if not only: print(series.judge(s,[json.loads((out/"perf.json").read_text())],ch))
