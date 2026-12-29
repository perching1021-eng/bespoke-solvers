# One reaction, scored runs of 08a2fbcc against the reference on 400x160 (recipe of record o022-reference-one-reaction-400x160; at 0.1 s the whole step series counts, as ADR-0010 asks when it does not fall)
cd ~/bespoke-solvers/results/o022/runs; Q=../../scored; A="nice -n 19 taskset -c 38 python3 -I $Q/acc/accuracy.py --spec $Q/spec.json --variant one-reaction"; M=from-m4
for part in ${PARTS:-main}; do r="--run ours=$Q/scored-one/one-reaction-$part --run openfoam=L1-stock"
$A --ref $M/T3-mp-co00125,$M/T3-cont-co005 --ref-coarser P2-mp-co00125,T2-bal-co005 --ref-step $M/T3-mp-co005:T3-mp-co0025:$M/T3-mp-co00125 --ref-step $M/T3-cont-co01:$M/T3-cont-co005 $r --out $Q/one-$part-a.json > $Q/one-$part-a.txt
$A --ref $M/T3-cont-co01 --ref-coarser T2-bal-co01 --ref-step T2-bal-co01:T2-bal-co005 $r --out $Q/one-$part-b.json > $Q/one-$part-b.txt
python3 -I - $Q/one-$part <<'X'
import json,sys
p=sys.argv[1]; a,b=(json.load(open(f"{p}-{k}.json")) for k in "ab"); a["times"]["0.5"]=b["times"]["0.5"]; json.dump(a,open(p+".json","w"),indent=1)
s=json.load(open("../../scored/spec.json"))["accuracy"]
print("==",p.split("/")[-1])
for t in ("0.1","0.2","0.3","0.5"):
    o=a["times"][t]; e,of,u=o["runs"]["ours"],o["runs"]["openfoam"],o["u"]; cap=lambda q:s["caps"].get(q,s["caps"]["fields"])
    print(t,o["reference"],"steps",o["step_series"],"asym",max(o["asymmetry_K"].values()))
    for q in s["fields"]["one-reaction"]+["heat","peak_T","flame_mm"]:
        bar=min(of[q],cap(q)); print(f"   {q:9s} ours {e[q]:.1e} + u {u[q]:.1e} = {e[q]+u[q]:.1e}  bar {bar:.1e} (OpenFOAM {of[q]:.1e})", "ok" if e[q]+u[q]<=bar and u[q]<=cap(q)*s["max_uncertainty_over_cap"][t] and u[q]<=of[q]/2 else "NOT OK")
X
done
