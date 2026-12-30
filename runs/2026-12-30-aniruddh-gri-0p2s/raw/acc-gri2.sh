# acc-gri2.sh : GRI against the reference under the rule of 29 Dec 23:00 UTC (ADR-0010, section 3): u = mesh + 400x160 pair at 0.2 s + 200x80 pair. Needs scored/acc2 (accuracy.py of #226). START=... only for tests.
# Writes scored/gri2-{main,finer}.json, prints all twelve entries per time; at 0.2 s also the old maxCo 0.2 run, which is shown and not used.
cd ~/bespoke-solvers/results/o023sp; Q=../scored; R=../o022/runs/G4-lin-co005-co01; P=${START:-G4-lin-co01,../o022/runs/G4-lin-co01-cont2}; TAG=${START:+test-}
[ -d G4-lin-co02-view ] || { mkdir G4-lin-co02-view; for x in system 0.1 0.2; do ln -s ../G4-lin-co02/$x G4-lin-co02-view/; done; }   # its 0.02 s snapshot is not complete
for part in main finer; do nice -n 19 taskset -c 39 python3 -I $Q/acc2/accuracy.py --spec $Q/spec.json --variant gri --ref $R,$R-b --ref-coarser G2-lin-cont-co01,G2-lin-co02 --ref-step G4-lin-co01:$R --ref-step G2-lin-co02:G2-lin-cont-co01 --ref-start $P:$R@0.2 \
 --run ours=$Q/scored-gri/gri-$part --run ours-no-reuse=$Q/scored-gri/gri-main-no-reuse --run openfoam=tdac100 --run openfoam-scored=tdac200 --run old-maxCo-0.2=G4-lin-co02-view --out $Q/${TAG}gri2-$part.json > $Q/${TAG}gri2-$part.txt || { tail -3 $Q/${TAG}gri2-$part.txt; exit 1; }; done
python3 -I - $Q/${TAG}gri2 <<'X'
import json,sys
m,f=(json.load(open(f"{sys.argv[1]}-{k}.json"))["times"] for k in ("main","finer")); s=json.load(open("../scored/spec.json"))["accuracy"]
cap=lambda q:s["caps"].get(q,s["caps"]["fields"]); skip={(str(x["time_s"]),x["quantity"]) for x in s["not_scored"] if x["variant"]=="gri"}
for t in ("0.1","0.2","0.3","0.5"):
    o=m[t]
    if not o.get("u"): print(f"\n{t} s:",o.get("missing","no u yet")); continue
    r,u,st=o["runs"],o["u"],o.get("start"); old=r.get("old-maxCo-0.2"); asy=o["asymmetry_K"]
    print(f"\n{t} s: reference {o['reference']}, asymmetry [K] {({k:float('%.2g'%v) for k,v in asy.items()})}; steps {o['step_series']}"+(f"; start {st['pair']} at {st['at']} s, not faded: {st['not_faded']}" if st else ""))
    print("| | left of the start | u | limit of u | ours | without reuse | ours + u | bar | OpenFOAM 100x40 | OpenFOAM 200x80 | ours, finer | old run, not used | |\n"+"|---"*13+"|")
    for q in s["fields"]["gri"]+["heat","peak_T","flame_mm"]:
        of,e=r["openfoam"][q],r["ours"][q]; lim=min(cap(q)*s["max_uncertainty_over_cap"][t],of/2); bar=min(of,cap(q)); fi=f[t]["runs"]["ours"][q]
        why=[w for w,b in (("u over its limit",u[q]>lim),("MISSED",e+u[q]>bar),("grows on the finer mesh",fi>e+u[q])) if b]
        print("| "+" | ".join([q]+[f"{x:.1e}" if x is not None else "-" for x in (st["change"][q] if st else None,u[q],lim,e,r["ours-no-reuse"][q],e+u[q],bar,of,r["openfoam-scored"][q],fi,old[q] if old else None)]+["not scored" if (t,q) in skip else ", ".join(why) or "ok"])+" |")
    print("species over 1 % / 10 %:",{n:(x["over_1pct"],x["over_10pct"]) for n,x in o["species"].items()})
X
