# acc-tut.sh : the frozen solver on 100x40 at 0.1 m/s (result B) against the references of the scored runs, by the same recipes as acc-gri3.sh and acc-one3 (u must come out the same). Writes scored/gri3-tut.json, one3-tut.json.
Q=~/bespoke-solvers/results/scored; T="nice -n 19 taskset -c 39 python3 -I $Q/acc4/kit/cases/counterflow2d/accuracy.py"
( cd ~/bespoke-solvers/results/o023sp; R=../o022/runs/G4-lin-co005-co01
$T --variant gri --ref $R,$R-b --ref-coarser G2-lin-cont-co01,G2-lin-co02 --ref-step G4-lin-co01:$R --ref-step G2-lin-co02:G2-lin-cont-co01 --ref-start G4-lin-co01,../o022/runs/G4-lin-co01-cont2:$R@0.2 \
 --run ours=$Q/scored-tut/gri-tutorial-mesh --run openfoam=tdac100 --out $Q/gri3-tut.json > $Q/gri3-tut.txt || tail -3 $Q/gri3-tut.txt ) &
( cd ~/bespoke-solvers/results/o022/runs; M=from-m4; r="--run ours=$Q/scored-tut/one-reaction-tutorial-mesh --run openfoam=L1-stock"
$T --variant one-reaction --ref $M/T3-mp-co00125,$M/T3-cont-co005 --ref-coarser P2-mp-co00125,T2-bal-co005 --ref-step $M/T3-mp-co005:T3-mp-co0025:$M/T3-mp-co00125 --ref-step $M/T3-cont-co01:$M/T3-cont-co005 $r --out $Q/one3-tut-a.json > $Q/one3-tut-a.txt
$T --variant one-reaction --ref $M/T3-cont-co01 --ref-coarser T2-bal-co01 --ref-step T2-bal-co01:T2-bal-co005 $r --out $Q/one3-tut-b.json > $Q/one3-tut-b.txt ) & wait
cd $Q; python3 -I - <<'X'
import json
a,b=(json.load(open(f"one3-tut-{k}.json")) for k in "ab"); a["times"]["0.5"]=b["times"]["0.5"]; json.dump(a,open("one3-tut.json","w"),indent=1)
s=json.load(open("acc4/kit/bench/eval/counterflow2d.json"))["accuracy"]; cap=lambda q:s["caps"].get(q,s["caps"]["fields"])
for v,n in (("gri","gri3"),("one-reaction","one3")):
    d,m=(json.load(open(f"{n}-{k}.json"))["times"] for k in ("tut","main")); skip={(str(x["time_s"]),x["quantity"]) for x in s["not_scored"] if x["variant"]==v}
    for t in ("0.1","0.2","0.3","0.5"):
        o=d[t]
        if not o.get("u"): print(f"\n{v} {t} s: no reference yet"); continue
        print(f"\n{v}, {t} s: reference {o['reference']}; same u and reference as the scored run: {o['u']==m[t]['u'] and o['reference']==m[t]['reference']}; run {o['folder']['ours']} {o['mesh']['ours']}\n| | ours 100x40 | u | ours + u | bar | OpenFOAM 100x40 | ours, scored mesh | |\n"+"|---"*8+"|")
        for q in s["fields"][v]+["heat","peak_T","flame_mm"]:
            e,of,u=o["runs"]["ours"][q],o["runs"]["openfoam"][q],o["u"][q]; bar=min(of,cap(q)); lim=min(cap(q)*s["max_uncertainty_over_cap"][t],of/2)
            print(f"| {q} | {e:.1e} | {u:.1e} | {e+u:.1e} | {bar:.1e} | {of:.1e} | {m[t]['runs']['ours'][q]:.1e} | "+("not scored" if (t,q) in skip else "INCOMPLETE" if u>lim else "MISSED" if e+u>bar else "ok")+" |")
X
