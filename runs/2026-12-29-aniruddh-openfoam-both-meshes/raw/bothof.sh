# bothof.sh : OpenFOAM as shipped on both meshes, and ours, against the reference on 400x160; with GRI also the count over all species. GRI only at times the reference has.
cd ~/bespoke-solvers/results/o022/runs; nice -n 19 taskset -c 19 python3 -I - <<'X'
import sys,json,os; sys.path.insert(0,'../../scored/acc')
from accuracy import state,errors,species,species_line
from pathlib import Path as P
s=json.load(open("../../scored/spec.json"))["accuracy"]; Q="../../scored/scored-"; O="../../o023sp/"
G="G4-lin-co005-co01"; M="from-m4/"
C={"one-reaction":({"0.1":M+"T3-mp-co00125","0.2":M+"T3-cont-co005","0.3":M+"T3-cont-co005","0.5":M+"T3-cont-co01"},{"OF 100x40":"L1-stock","OF 200x80":"L2-stock","ours":Q+"one/one-reaction-main"}),
 "gri":({"0.1":G,"0.2":G,"0.3":G+"-b","0.5":G+"-b"},{"OF 100x40":O+"tdac100","OF 200x80":O+"tdac200","ours":Q+"gri/gri-main","ours no reuse":Q+"gri/gri-main-no-reuse","ours finer":Q+"gri/gri-finer","plain GRI 100x40":O+"gri100"})}
for v,(ref,runs) in C.items():
    F=s["fields"][v]+(["NO"] if v=="gri" else []); qs=s["fields"][v]+["heat","peak_T","flame_mm"]; T=[t for t in ref if os.path.isfile(f"{ref[t]}/{t}/Qdot")]; E={}
    for t in T:
        R=state([P(ref[t])],t,F); E[t]={k:errors(state([P(d)],t,F),R)[0] for k,d in runs.items()}
    for k in runs:
        print(f"\n{v}, {k}\n| | "+" | ".join(T)+" |\n"+"|---"*(len(T)+1)+"|")
        for q in qs: print(f"| {q} | "+" | ".join("%.2e"%E[t][k][q] for t in T)+" |")
    if v=="gri":
        for t in T:
            for k,d in runs.items(): print("species",t,k,":",species_line(species(P(d),P(ref[t]),t)))
X
