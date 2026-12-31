# fs400.sh : effect of OpenFOAM's first time step on 400x160 (firststep/), next to 200x80 and 100x40. Prints what exists. Changes rms/range on 100x40; the last run of a pair is the reference.
cd ~/bespoke-solvers/results/firststep; tail -n +1 ../det/first3.out; nice -n 19 taskset -c 39 python3 -I - <<'P'
import sys; sys.path.insert(0,'../scored/acc4/kit/cases/counterflow2d')
from accuracy import state, errors, speed_change
from pathlib import Path as P
F=["T","CH4","O2","CO2","H2O","Ux","Uy"]; O=P("../o022/runs"); M=O/"from-m4"; H=P("../holdout/ref")
G=lambda *x:[P(y) for y in x]
pairs=[("100x40, 0.1 m/s, 1e-6 to 1e-7",[O/"P1-mp-co005"],G("m100-1e-7")),("100x40, 0.1 m/s, 1e-7 to 1e-8",G("m100-1e-7"),G("m100-1e-8")),
 ("200x80, 0.1 m/s, 1e-6 to 1e-7",[O/"P2-mp-co005",P("m200c-1e-6")],G("m200-1e-7","m200c-1e-7")),
 ("400x160, 0.1 m/s, 1e-6 to 1e-7",[M/"T3-mp-co005",M/"T3-cont-co005"],G("m400-1e-7","m400c-1e-7")),
 ("400x160, 0.1 m/s, 1e-7 to 1e-8",G("m400-1e-7"),G("m400-1e-8")),
 ("400x160, 0.1 m/s, 1e-6 lab PC to 1e-6 host6",[M/"T3-mp-co005"],G("m400-1e-6")),
 ("400x160, 0.1 m/s, 1e-6 host6 to 1e-7",G("m400-1e-6"),G("m400-1e-7")),
 ("400x160, 0.2 m/s, 1e-6 to 1e-7",[H/"one400-mp-co005",H/"one400-cont-co005"],G("h400-1e-7","h400c-1e-7")),
 ("400x160, 0.2 m/s, 1e-7 to 1e-8",G("h400-1e-7","h400c-1e-7"),G("h400-1e-8","h400c-1e-8"))]
print("| pair | t [s] | "+" | ".join(F+["heat","peak_T","flame_mm","velocities","asymmetry [K]"])+" |\n"+"|---"*14+"|")
for n,a,b in pairs:
    for t in ("0.01","0.02","0.05","0.1","0.2"):
        ok=lambda r:any((x/t/"T").is_file() and (x/t/"Qdot").is_file() and (x/t/"U").is_file() for x in r)
        if ok(a) and ok(b):
            x,y=state(a,t,F),state(b,t,F); e=errors(x,y)[0]; print(f"| {n} | {t} | "+" | ".join(f"{e[q]:.1e}" for q in F+["heat","peak_T","flame_mm"])+f" | {100*speed_change(x,y):.2g} % | {x['asymmetry_K']:.2g}, {y['asymmetry_K']:.2g} |")
P
