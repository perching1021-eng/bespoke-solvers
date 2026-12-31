# at05.sh : everything due when the main GRI reference has reached 0.5 s, in one go: acc-gri3, then acc-tut and vel side by side, then share. Built from those files.
mkdir -p ~/bespoke-solvers/results/scored/at05; cd ~/bespoke-solvers/results/scored/at05
cat > acc-gri3.sh <<'ENDOF_acc-gri3'
# acc-gri2.sh : GRI against the reference under the rule of 29 Dec 23:00 UTC (ADR-0010, section 3): u = mesh + 400x160 pair at 0.2 s + 200x80 pair. Needs scored/acc2 (accuracy.py of #226). START=... only for tests.
# Writes scored/gri3-{main,finer}.json, prints all twelve entries per time; at 0.2 s also the old maxCo 0.2 run, which is shown and not used.
cd ~/bespoke-solvers/results/o023sp; Q=../scored; R=../o022/runs/G4-lin-co005-co01; P=${START:-G4-lin-co01,../o022/runs/G4-lin-co01-cont2}; TAG=${START:+test-}
[ -d G4-lin-co02-view ] || { mkdir G4-lin-co02-view; for x in system 0.1 0.2; do ln -s ../G4-lin-co02/$x G4-lin-co02-view/; done; }   # its 0.02 s snapshot is not complete
for part in main finer; do nice -n 19 taskset -c 39 python3 -I $Q/acc4/kit/cases/counterflow2d/accuracy.py --spec $Q/acc4/kit/bench/eval/counterflow2d.json --variant gri --ref $R,$R-b --ref-coarser G2-lin-cont-co01,G2-lin-co02 --ref-step G4-lin-co01:$R --ref-step G2-lin-co02:G2-lin-cont-co01 --ref-start $P:$R@0.2 --ref-first $Q/../o022/runs/from-m4/T3-mp-co005,$Q/../o022/runs/from-m4/T3-cont-co005:$Q/../firststep/m400-1e-7,$Q/../firststep/m400c-1e-7 \
 --run ours=$Q/scored-gri/gri-$part --run ours-no-reuse=$Q/scored-gri/gri-main-no-reuse --run openfoam=tdac100 --run openfoam-scored=tdac200 --run old-maxCo-0.2=G4-lin-co02-view --out $Q/${TAG}gri3-$part.json > $Q/${TAG}gri3-$part.txt || { tail -3 $Q/${TAG}gri3-$part.txt; exit 1; }; done
python3 -I - $Q/${TAG}gri3 <<'X'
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
grep -h "largest velocities\|largest difference\|^t " $Q/${TAG}gri3-main.txt
python3 -I - <<'Y'
import json
for k in ("main","finer"):
    a,b=(json.load(open(f"../scored/{n}-{k}.json"))["times"] for n in ("gri2","gri3"))
    print(k,"same numbers as before:",all(a[t].get(x)==b[t].get(x) for t in ("0.1","0.2","0.3") for x in ("u","runs")))
Y
ENDOF_acc-gri3
cat > acc-tut.sh <<'ENDOF_acc-tut'
# acc-tut.sh : the frozen solver on 100x40 at 0.1 m/s (result B) against the references of the scored runs, by the same recipes as acc-gri3.sh and acc-one3 (u must come out the same). Writes scored/gri3-tut.json, one3-tut.json.
Q=~/bespoke-solvers/results/scored; T="nice -n 19 taskset -c 39 python3 -I $Q/acc4/kit/cases/counterflow2d/accuracy.py"
( cd ~/bespoke-solvers/results/o023sp; R=../o022/runs/G4-lin-co005-co01
$T --variant gri --ref $R,$R-b --ref-coarser G2-lin-cont-co01,G2-lin-co02 --ref-step G4-lin-co01:$R --ref-step G2-lin-co02:G2-lin-cont-co01 --ref-start G4-lin-co01,../o022/runs/G4-lin-co01-cont2:$R@0.2 --ref-first $Q/../o022/runs/from-m4/T3-mp-co005,$Q/../o022/runs/from-m4/T3-cont-co005:$Q/../firststep/m400-1e-7,$Q/../firststep/m400c-1e-7 \
 --run ours=$Q/scored-tut/gri-tutorial-mesh --run openfoam=tdac100 --out $Q/gri3-tut.json > $Q/gri3-tut.txt || tail -3 $Q/gri3-tut.txt ) &
( cd ~/bespoke-solvers/results/o022/runs; M=from-m4; r="--run ours=$Q/scored-tut/one-reaction-tutorial-mesh --run openfoam=L1-stock"
$T --variant one-reaction --ref $M/T3-mp-co00125,$M/T3-cont-co005 --ref-coarser P2-mp-co00125,T2-bal-co005 --ref-step $M/T3-mp-co005:T3-mp-co0025:$M/T3-mp-co00125 --ref-step $M/T3-cont-co01:$M/T3-cont-co005 $r --out $Q/one3-tut-a.json > $Q/one3-tut-a.txt
$T --variant one-reaction --ref $M/T3-cont-co01 --ref-coarser T2-bal-co01 --ref-step T2-bal-co01:T2-bal-co005 $r --out $Q/one3-tut-b.json > $Q/one3-tut-b.txt ) & wait
cd $Q; python3 -I - <<'X'
import json
a,b=(json.load(open(f"one3-tut-{k}.json")) for k in "ab"); a["times"]["0.5"]=b["times"]["0.5"]; json.dump(a,open("one3-tut.json","w"),indent=1)
import subprocess,sys; subprocess.run([sys.executable,"addfirst.py","one3-tut.json","main"],check=True)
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
ENDOF_acc-tut
cat > vel.sh <<'ENDOF_vel'
# vel.sh : largest |Ux| and |Uy| of every reference run (joined snapshots) next to its partners, at each time it has; and the smallest step per maxCo in the start. False velocities show an unstable step (step 0 of the hold-out, 30 Dec); the asymmetry does not.
cd ~/bespoke-solvers/results; nice -n 19 python3 -I - <<'X'
from pathlib import Path
import re
def U(d):
    s=(d/'U').read_text(); a=s.index('internalField')
    if 'nonuniform' not in s[a:a+40]: return None
    a=s.index('(\n',a)+2; b=s.index('\n)',a); x=y=0.
    for l in s[a:b].split('\n'):
        p=l[1:-1].split(); x=max(x,abs(float(p[0]))); y=max(y,abs(float(p[1])))
    return x,y
G=[("step 0, chemistry off, 0.2 m/s","holdout/start/co*"),("step 0 to 20 ms","holdout/start20/co*"),("GRI, 0.1 m/s, 400x160","o022/runs/G4-lin-co*"),("one reaction, 0.2 m/s","holdout/ref/one*")]
for name,g in G:
    print("==",name)
    T={}
    for d in sorted(Path('.').glob(g)):
        for t in d.iterdir():
            if re.fullmatch(r'0\.\d+',t.name) and t.name in ("0.005","0.01","0.015",'0.02','0.05','0.1','0.2','0.3','0.5') and (t/'U').is_file():
                u=U(t)
                if u: T.setdefault(float(t.name),[]).append((d.name,u))
    for t in sorted(T):
        print(f"{t:g} s: "+"; ".join(f"{n} {x:.4f} {y:.4f}" for n,(x,y) in T[t]))
X
ENDOF_vel
cat > share.sh <<'ENDOF_share'
# share.sh : largest u as a share of its limit, per variant and time, and every entry over it
cd ~/bespoke-solvers/results/scored; python3 -I - <<'P'
import json,os
s=json.load(open("acc4/kit/bench/eval/counterflow2d.json"))["accuracy"]; cap=lambda q:s["caps"].get(q,s["caps"]["fields"])
for v,f in (("gri","gri3-main"),("one-reaction","one3-main"),("one-reaction","hold-one"),("gri","gri3-tut"),("one-reaction","one3-tut")):
    T=json.load(open(f+".json"))["times"]; skip={(str(x["time_s"]),x["quantity"]) for x in s["not_scored"] if x["variant"]==v}
    for t in ("0.1","0.2","0.3","0.5"):
        o=T[t]
        if not o.get("u"): continue
        r=[]
        for q in s["fields"][v]+["heat","peak_T","flame_mm"]:
            if (t,q) in skip: continue
            of,u=o["runs"]["openfoam"][q],o["u"][q]; lim=min(cap(q)*s["max_uncertainty_over_cap"][t],of/2); r.append((u/lim,q))
        r.sort(reverse=True); print(f,t,"first step in u:",o.get("first",{}).get("in_u")," ".join(f"{q} {100*x:.0f}%" for x,q in r[:6]))
P
ENDOF_share
ls ~/bespoke-solvers/results/o022/runs/G4-lin-co005-co01-b/0.5/{T,U,Qdot,OH,CO} >/dev/null || { echo "0.5 s is not complete yet"; exit 1; }
bash acc-gri3.sh > acc-gri3.out 2>&1 || { cat acc-gri3.out; exit 1; }
bash acc-tut.sh > acc-tut.out 2>&1 & bash vel.sh > vel.out 2>&1 & wait; bash share.sh > share.out 2>&1
cat acc-gri3.out acc-tut.out vel.out share.out
echo; echo "== condition (1): GRI at 0.5 s"; python3 -I - <<'P'
import json
s=json.load(open("../acc4/kit/bench/eval/counterflow2d.json"))["accuracy"]; cap=lambda q:s["caps"].get(q,s["caps"]["fields"])
m,f=(json.load(open(f"../gri3-{k}.json"))["times"]["0.5"] for k in ("main","finer")); r,u=m["runs"],m["u"]; n=0; Q=s["fields"]["gri"]+["heat","peak_T","flame_mm"]; w=(0,"")
for q in Q:
    of,e=r["openfoam"][q],r["ours"][q]; lim=min(cap(q)*s["max_uncertainty_over_cap"]["0.5"],of/2); ok=u[q]<=lim and e+u[q]<=min(of,cap(q)); n+=ok; w=max(w,(u[q]/lim,q))
    if not ok: print("  FAILS:",q,"u",u[q],"limit",lim,"ours",e,"bar",min(of,cap(q)))
print(f"{n} of {len(Q)} pass; largest u {100*w[0]:.0f} % of its limit ({w[1]}); asymmetry [K]",m["asymmetry_K"],"; first step",m.get("first"))
P
