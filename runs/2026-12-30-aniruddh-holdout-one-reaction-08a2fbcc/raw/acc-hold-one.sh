# acc-hold-one.sh : one reaction, hold-out at 0.2 m/s, by the recipe of the main reference (record o022-reference-one-reaction-400x160; the whole step series counts at 0.1 s if it does not fall). Written before our run.
# 30 Dec, after step 0 (0.1 is out; ADR-0010 section 8): 0.0125 at 0.1 s, 0.025 at 0.2 and 0.3 s, 0.05 at 0.5 s, each with the run at twice the step or, at 0.5 s, the pair 0.05 and 0.025 on 200x80. DIR: folder of the runs (a rehearsal's, for example).
# WHAT=ref : only the references: asymmetry and u, without our result (it need not exist). WHAT=score : with ours.
cd ~/bespoke-solvers/results/holdout/${DIR:-ref}; Q=../../scored; A="nice -n 19 taskset -c ${CPU:-39} python3 -I $Q/acc4/kit/cases/counterflow2d/accuracy.py --spec $Q/acc4/kit/bench/eval/counterflow2d.json --variant one-reaction"
r="--run openfoam=of-one100"; [ "$WHAT" = score ] && r="$r --run ours=${OURS:-$Q/scored-hold-one/one-reaction-holdout}"
$A --ref one400-mp-co00125,one400-cont-co0025 --ref-coarser one200-mp-co00125,one200-co0025 --ref-step one400-mp-co005:one400-mp-co0025:one400-mp-co00125 --ref-step one400-cont-co005:one400-cont-co0025 $r --out $Q/hold-one-a.json > $Q/hold-one-a.txt || { tail -2 $Q/hold-one-a.txt; exit 1; }
if [ -f one400-cont-co005-b/0.5/T ]; then $A --ref one400-cont-co005-b --ref-coarser one200-co005 --ref-step one200-co005:one200-co0025 $r --out $Q/hold-one-b.json > $Q/hold-one-b.txt || exit 1; else rm -f $Q/hold-one-b.json; fi
python3 -I - $Q/hold-one <<'X'
import json,os,sys
p=sys.argv[1]; a=json.load(open(p+"-a.json"))
if os.path.exists(p+"-b.json"): a["times"]["0.5"]=json.load(open(p+"-b.json"))["times"]["0.5"]
json.dump(a,open(p+".json","w"),indent=1)
import subprocess
if os.path.exists("../../firststep/h400c-1e-7/0.2/T"): subprocess.run([sys.executable,"../../scored/addfirst.py",p+".json","holdout"],check=True); a=json.load(open(p+".json"))
else: print("PREVIEW: u lacks the first time step, its runs are not there yet")
s=json.load(open("../../scored/acc4/kit/bench/eval/counterflow2d.json"))["accuracy"]; cap=lambda q:s["caps"].get(q,s["caps"]["fields"])
for t in ("0.1","0.2","0.3","0.5"):
    o=a["times"].get(t,{}); print(f"\n{t} s:",o.get("reference","no reference yet"),"asymmetry [K]",{k:float("%.2g"%v) for k,v in o.get("asymmetry_K",{}).items()},"steps",o.get("step_series"),"velocities",{k:"%.2g %%"%(100*v) for k,v in o.get("speed_change",{}).items()})
    if not o.get("u"): continue
    u,of,e=o["u"],o["runs"]["openfoam"],o["runs"].get("ours")
    print("| | u | limit of u | OpenFOAM 100x40 | bar | ours | ours + u | |\n"+"|---"*8+"|")
    for q in s["fields"]["one-reaction"]+["heat","peak_T","flame_mm"]:
        lim,bar=min(cap(q)*s["max_uncertainty_over_cap"][t],of[q]/2),min(of[q],cap(q)); w=(["u over its limit"] if u[q]>lim else [])+(["MISSED"] if e and e[q]+u[q]>bar else [])
        print(f"| {q} | {u[q]:.1e} | {lim:.1e} | {of[q]:.1e} | {bar:.1e} | "+(f"{e[q]:.1e} | {e[q]+u[q]:.1e}" if e else "- | -")+f" | {', '.join(w) or 'ok'} |")
X
