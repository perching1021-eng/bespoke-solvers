"""O-019 H1: epsilon of a profile CSV as written, and with uu / ww divided by the centre-averaging variance ratios r_u / r_w
(from h1_filter.py on a snapshot of the same run), using compare.py's own functions. Also prints w'+ and u'+ against MKM at the rows.
usage: h1_eps.py <compare.py dir> <MKM refdir> <profile.csv> <h1.csv> <h2.csv> <ratios.json> [label]"""
import json, math, sys
from pathlib import Path

sys.path.insert(0, sys.argv[1])
import compare as C  # noqa: E402

refdir, prof, h1, h2, rat = Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]), Path(sys.argv[5]), json.load(open(sys.argv[6]))
label = sys.argv[7] if len(sys.argv) > 7 else prof.parent.name
ref, _ = C.load_mkm(refdir)


def corrected(d, mode):
    d = {k: list(v) for k, v in d.items()}
    n = len(d["y_over_delta"])
    assert n == len(rat["r_w"]), (n, len(rat["r_w"]))
    if mode in ("w", "uw"):
        d["ww"] = [x / r for x, r in zip(d["ww"], rat["r_w"])]
    if mode in ("u", "uw"):
        d["uu"] = [x / r for x, r in zip(d["uu"], rat["r_u"])]
    return d


meta, d = C.load_profile(prof)
hm1, hd1 = C.load_profile(h1)
hm2, hd2 = C.load_profile(h2)
res = {}
for mode in ("as-written", "w", "uw"):
    dd = d if mode == "as-written" else corrected(d, mode)
    sim, ut, ret, _ = C.wall_units(meta, dd)
    e = C.errors(ref, sim)
    hs = [C.wall_units(hm1, hd1 if mode == "as-written" else corrected(hd1, mode), ut_override=ut)[0],
          C.wall_units(hm2, hd2 if mode == "as-written" else corrected(hd2, mode), ut_override=ut)[0]]
    s = C.half_spread(ref, hs[0], hs[1])
    res[mode] = {q: (e[q], s[q]) for q in C.QUANTS}
    res[mode]["Re_tau"] = ret
    if mode == "as-written":
        prof_rows = sim
print(f"{label}: Re_tau {res['as-written']['Re_tau']:.1f}")
print(f"| q | eps as written (sigma) | eps with ww / r_w | eps with uu / r_u and ww / r_w |")
print("|---|---|---|---|")
for q in C.QUANTS:
    a, b, c = res["as-written"][q], res["w"][q], res["uw"][q]
    print(f"| {q} | {a[0]:.4f} ({a[1]:.4f}) | {b[0]:.4f} ({b[1]:.4f}) | {c[0]:.4f} ({c[1]:.4f}) |")
print()
print("y+     w'+ ours  w'+ /sqrt(r_w)  w'+ MKM   |  u'+ ours  u'+ /sqrt(r_u)  u'+ MKM")
for j in range(0, len(prof_rows["y+"]), 2):
    yp = prof_rows["y+"][j]
    mk = lambda q: C.interp(ref["y+"], ref[q], yp)
    print(f"{yp:6.1f}  {prof_rows['wrms+'][j]:.3f}     {prof_rows['wrms+'][j] / math.sqrt(rat['r_w'][j]):.3f}           {mk('wrms+'):.3f}"
          f"     |  {prof_rows['urms+'][j]:.3f}     {prof_rows['urms+'][j] / math.sqrt(rat['r_u'][j]):.3f}          {mk('urms+'):.3f}")
json.dump(res, open(str(Path(sys.argv[6]).with_suffix("")) + f"-eps-{label}.json", "w"), indent=1)
