# A-068 prediction model (pre-registration, written before any host6 timing). Inputs: v9a2 per-point medians on lab-4 (card
# scorecard-v9-d1-levers-ofhyg-a2, s/step), lab-4 triad (t008-triad-lab-12900k-4), host6 triad (h6-triad-s0, -2s).
# t(np) = t1 * [ (1-f) * (F_ref/F(np)) / np + f * BW_ref(1) / BW(np) ]   (compute part scales with ranks and clock; memory part with
# aggregate bandwidth). f fitted on lab-4 at np 2 and at np 4 separately (clock ~4.9 GHz there); the two fits bracket the prediction.
lab4 = {  # size: (ours t1,t2,t4 ; OF t1,t2,t4)
  'stock': ((0.01262, 0.006899, 0.004129), (0.06995, 0.04094, 0.02684)),
  'x4':    ((0.04918, 0.02805, 0.01856),   (0.3244, 0.2159, 0.1569)),
  'x16':   ((0.2059, 0.126, 0.09438),      (1.499, 1.18, 0.9332)),
}
ours_np8_lab4 = {'stock': 0.0036225, 'x4': 0.0168515}            # v9a2-ctl-np8-lab-12900k-4 (curve points, spread 21.8 / 10.7 %)
bw_l4 = {1: 23.6, 2: 25.7, 4: 32.9, 8: 33.7}
bw_h6 = {1: 14.7, 2: 25.8, 4: 35.9, 8: 40.2, 16: 80.4, 18: 83.2}  # 16 = 8+8: 2 x package-0's 8 (ASSUMED additive; 9+9 measured 83.2)
# Addendum 1 (08:24 UTC): np 1-8 run on package 1. H6_S1="1:a,2:b,4:c,8:d" (h6-triad-s1curve medians, GB/s) replaces np 1-8 and
# makes 16 = package 1's 8 + package 0's 8 (40.2; ASSUMED additive); 18 stays the measured 9+9. Nothing else changes.
import os
if os.environ.get('H6_S1'):
    s1 = {int(k): float(v) for k, v in (kv.split(':') for kv in os.environ['H6_S1'].split(','))}
    bw_h6.update({n: s1[n] for n in (1, 2, 4, 8)}); bw_h6[16] = s1[8] + 40.2
    print(f"H6_S1: package-1 curve {s1}; bw_h6 = {bw_h6}")
F_ref = 4.9
F_h6 = {'mid': {1: 4.0, 2: 4.0, 4: 3.6, 8: 3.0, 16: 3.0, 18: 3.0},
        'lo':  {1: 4.0, 2: 3.8, 4: 3.3, 8: 2.7, 16: 2.7, 18: 2.7},
        'hi':  {1: 4.0, 2: 4.0, 4: 3.8, 8: 3.4, 16: 3.4, 18: 3.4}}
dt_ours, dt_of = 0.229785, 0.2   # ours: main's controller on D1 + v9 keys (a063-regate-v9keys-lab-12900k-4); OF: stock 0.2
NPS = [1, 2, 4, 8, 16, 18]

def fit(t, np_):
    t1, tn = t[0], t[{2: 1, 4: 2}[np_]]
    return (tn / t1 - 1 / np_) / (bw_l4[1] / bw_l4[np_] - 1 / np_)

def model(t1, f, np_, F, bw, bw1):
    return t1 * ((1 - f) * (F_ref / F[np_]) / np_ + f * bw1 / bw[np_])

print("f fits (lab-4):")
fits = {}
for s, (o, F_) in lab4.items():
    fits[s] = {'ours': (fit(o, 2), fit(o, 4)), 'of': (fit(F_, 2), fit(F_, 4))}
    print(f"  {s:5s} ours f2 {fits[s]['ours'][0]:.2f} f4 {fits[s]['ours'][1]:.2f} | OF f2 {fits[s]['of'][0]:.2f} f4 {fits[s]['of'][1]:.2f}")
print("check: lab-4 ours np 8 predicted (f2..f4) vs measured:")
for s in ('stock', 'x4'):
    t1 = lab4[s][0][0]; pr = [t1 * ((1 - f) / 8 + f * bw_l4[1] / bw_l4[8]) for f in fits[s]['ours']]
    print(f"  {s}: {pr[0]*1e3:.2f}..{pr[1]*1e3:.2f} ms vs {ours_np8_lab4[s]*1e3:.2f} ms")
print("\nhost6 predictions (ms/step; central = mid clock, mean of f2/f4 times; range = all f x clock combinations):")
res = {}
for s in lab4:
    res[s] = {}
    for code, i in (('ours', 0), ('of', 1)):
        t1 = lab4[s][i][0]; row = {}
        for np_ in NPS:
            vals = [model(t1, f, np_, F_h6[c], bw_h6, bw_l4[1]) for f in fits[s][code] for c in F_h6]
            cen = sum(model(t1, f, np_, F_h6['mid'], bw_h6, bw_l4[1]) for f in fits[s][code]) / 2
            row[np_] = (cen, min(vals), max(vals))
        res[s][code] = row
    for code in ('ours', 'of'):
        print(f"  {s:5s} {code:4s} " + "  ".join(f"np{n}: {res[s][code][n][0]*1e3:7.1f} [{res[s][code][n][1]*1e3:.1f}-{res[s][code][n][2]*1e3:.1f}]" for n in NPS))
    eff = {c: {n: res[s][c][1][0] / (n * res[s][c][n][0]) for n in NPS} for c in ('ours', 'of')}
    print(f"  {s:5s} eff ours " + " ".join(f"{eff['ours'][n]:.2f}" for n in NPS) + " | OF " + " ".join(f"{eff['of'][n]:.2f}" for n in NPS))
    sp = {n: (res[s]['of'][n][0] / dt_of) / (res[s]['ours'][n][0] / dt_ours) for n in NPS}
    lo = {n: min((a / dt_of) / (b / dt_ours) for a in res[s]['of'][n][1:] for b in res[s]['ours'][n][1:]) for n in NPS}
    hi = {n: max((a / dt_of) / (b / dt_ours) for a in res[s]['of'][n][1:] for b in res[s]['ours'][n][1:]) for n in NPS}
    print(f"  {s:5s} speedup " + "  ".join(f"np{n}: {sp[n]:.2f} [{lo[n]:.1f}-{hi[n]:.1f}]" for n in NPS))
print("\nlab-4 v9a2 speedups (dt 0.22835) for reference:")
for s in lab4:
    print(f"  {s}: " + "  ".join(f"np{n}: {(lab4[s][1][i]/0.2)/(lab4[s][0][i]/0.22835):.2f}" for i, n in enumerate((1, 2, 4))))

# ---- Model B (used for the pre-registration): f from np 2 (exact there) + the lab-4 residual overhead o(np) in units of t1 ----
# o(4) measured for every code/size; o(8) measured for ours stock and x4 (v9a2 np 8 curve points); elsewhere o(8) = o(4) x the mean
# ours o(8)/o(4) ratio. np 16 and 18 (two packages): o = o(8) (central), x1.5 (high: cross-package exchange, ASSUMED).
# On host6 the overhead scales with memory bandwidth (central: BW_l4(np)/BW_h6(np)) or with clock (alt: F_ref/F_h6(np)).
print("\n==== Model B ====")
def mB(t1, f, np_, F, bw, bw1):
    return t1 * ((1 - f) * (F_ref / F[np_]) / np_ + f * bw1 / bw[np_])
o = {}
for s in lab4:
    o[s] = {}
    for code, i in (('ours', 0), ('of', 1)):
        t = lab4[s][i]; f = fits[s][code][0]
        o[s][code] = {2: 0.0, 4: t[2] / t[0] - mB(1, f, 4, {4: F_ref}, bw_l4, bw_l4[1])}
        if code == 'ours' and s in ours_np8_lab4:
            o[s][code][8] = ours_np8_lab4[s] / t[0] - mB(1, f, 8, {8: F_ref}, bw_l4, bw_l4[1])
ratio = sum(o[s]['ours'][8] / o[s]['ours'][4] for s in ours_np8_lab4) / len(ours_np8_lab4)
print(f"overheads o(np)/t1 on lab-4; mean ours o8/o4 = {ratio:.2f}")
for s in lab4:
    for code in ('ours', 'of'):
        o[s][code].setdefault(8, o[s][code][4] * ratio)
        print(f"  {s:5s} {code:4s} o4 {o[s][code][4]:.3f} o8 {o[s][code][8]:.3f}{'' if (code == 'ours' and s in ours_np8_lab4) else ' (o8 extrapolated)'}")
bwl4 = dict(bw_l4); bwl4[16] = bwl4[18] = 33.7
def predB(s, code, np_, Fk='mid', ov_scale='bw', cross=1.0):
    i = 0 if code == 'ours' else 1; t1 = lab4[s][i][0]; f = fits[s][code][0]
    base = mB(t1, f, np_, F_h6[Fk], bw_h6, bw_l4[1])
    if np_ == 1: return base
    on = o[s][code][min(np_, 8)] * (cross if np_ > 8 else 1.0)
    sc = (bwl4[np_] / bw_h6[np_]) if ov_scale == 'bw' else (F_ref / F_h6[Fk][np_]) * (8 / np_ if np_ > 8 else 1.0)
    return base + on * t1 * sc
out = {}
for s in lab4:
    out[s] = {}
    for code in ('ours', 'of'):
        out[s][code] = {}
        for n in NPS:
            cen = predB(s, code, n)
            alts = [predB(s, code, n, Fk, sc, cr) for Fk in F_h6 for sc in ('bw', 'clk') for cr in (1.0, 1.5)]
            out[s][code][n] = (cen, min(alts + [cen]), max(alts + [cen]))
    for code in ('ours', 'of'):
        print(f"  {s:5s} {code:4s} " + "  ".join(f"np{n}: {out[s][code][n][0]*1e3:.1f} [{out[s][code][n][1]*1e3:.1f}-{out[s][code][n][2]*1e3:.1f}]" for n in NPS))
    eff = {c: {n: out[s][c][1][0] / (n * out[s][c][n][0]) for n in NPS} for c in ('ours', 'of')}
    print(f"  {s:5s} eff  ours " + " ".join(f"{eff['ours'][n]:.2f}" for n in NPS) + " | OF " + " ".join(f"{eff['of'][n]:.2f}" for n in NPS))
    sp = {n: (out[s]['of'][n][0] / dt_of) / (out[s]['ours'][n][0] / dt_ours) for n in NPS}
    lo = {n: (out[s]['of'][n][1] / dt_of) / (out[s]['ours'][n][2] / dt_ours) for n in NPS}
    hi = {n: (out[s]['of'][n][2] / dt_of) / (out[s]['ours'][n][1] / dt_ours) for n in NPS}
    print(f"  {s:5s} spd  " + "  ".join(f"np{n}: {sp[n]:.2f} [{lo[n]:.1f}-{hi[n]:.1f}]" for n in NPS))
