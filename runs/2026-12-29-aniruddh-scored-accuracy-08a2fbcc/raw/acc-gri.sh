# GRI, scored runs of 08a2fbcc against the reference (recipe of record o022-gri-reference-0p1s). Times without a reference yet are listed as missing.
cd ~/bespoke-solvers/results/o023sp; Q=../scored
for part in ${PARTS:-main}; do nice -n 19 taskset -c 38 python3 -I $Q/acc/accuracy.py --spec $Q/spec.json --variant gri --ref ../o022/runs/G4-lin-co005-co01 --ref-coarser G2-lin-cont-co01,G2-lin-co02 --ref-step G4-lin-co01:../o022/runs/G4-lin-co005-co01 \
 --run ours=$Q/scored-gri/gri-$part --run ours-no-reuse=$Q/scored-gri/gri-main-no-reuse --run openfoam=tdac100 --out $Q/gri-$part.json > $Q/gri-$part.txt
python3 -I - $Q/gri-$part.json <<'X'
import json,sys
a=json.load(open(sys.argv[1])); s=json.load(open("../scored/spec.json"))["accuracy"]; print("==",sys.argv[1].split("/")[-1])
cap=lambda q:s["caps"].get(q,s["caps"]["fields"]); skip={(str(x["time_s"]),x["quantity"]) for x in s["not_scored"] if x["variant"]=="gri"}
for t in ("0.1","0.2","0.3","0.5"):
    o=a["times"][t]
    if not o.get("u"): print(t,o.get("missing","no u yet")); continue
    e,k,of,u=o["runs"]["ours"],o["runs"].get("ours-no-reuse"),o["runs"]["openfoam"],o["u"]; print(t,o["reference"],"steps",o["step_series"],"asym",o["asymmetry_K"])
    for q in s["fields"]["gri"]+["heat","peak_T","flame_mm"]:
        bar=min(of[q],cap(q)); ok=e[q]+u[q]<=bar and u[q]<=cap(q)*s["max_uncertainty_over_cap"][t] and u[q]<=of[q]/2
        print(f"   {q:9s} ours {e[q]:.1e} (no reuse {k[q]:.1e}) + u {u[q]:.1e} = {e[q]+u[q]:.1e}  bar {bar:.1e} (OpenFOAM {of[q]:.1e})", "not scored" if (t,q) in skip else "ok" if ok else "NOT OK")
    print("   species over 1 % / 10 %:",{n:(x["over_1pct"],x["over_10pct"],x["of"]) for n,x in o.get("species",{}).items()})
X
done
