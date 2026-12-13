#!/usr/bin/env python3
"""Desk bracket: what the ITEM 2 tuned-OpenFOAM configs would do to the v10 projection (o017-layout-projection-v10 proj.json), before v11.
OpenFOAM's projected step = t_comp + t_lat + t_bw (v10, network ASSUMED; v10's OF is stock tutorial). Every config scales OF's compute by
ITEM 1's hygiene factor and by its measured x16 np 4 step ratio to D* (lab-2 screen, item2-oftuned-screen-m2; D*'s decomposition gain at
np 4 is not carried to scale, where the model's OF decomposition is compact blocks already), and its latency by its measured Allreduce ratio to stock (item2-oftuned-mpicount-d1):
  lower end : all of t_lat is allreduces (scaled by k_lat), the effect's upper bound
  upper end : t_lat unchanged
t_bw unchanged (fewer GAMG iterations also cut halo bytes, so the lower end is not the floor of the bracket). Ours unchanged.
Usage: python3 s1desk.py PROJ_JSON"""
import json, sys
p = json.load(open(sys.argv[1]))
HYG = 0.954  # ITEM 1 paired x16 np 4 hygiene / stock (item1-ofhyg-retime-d1), applied to OF compute for every config
CFG = {"hygiene only": (HYG, 1.0), "D* (primary)": (HYG, 417 / 413), "C4 (S1)": (HYG * 0.728 / 0.891, 99.5 / 413), "C8 (S2)": (HYG * 0.761 / 0.891, 435 / 413)}
for kind in ("strong", "weak"):
    rows = p["abs"][f"**v10 base** (main: A-039 s1, exact split)|{kind}"]
    print(f"## {kind} (ratio pimpleFoam / ours; v10 base and the bracket per config)")
    print("| p | v10 | OF latency share | " + " | ".join(CFG) + " |")
    print("|---|---|---|" + "---|" * len(CFG))
    for a in rows:
        f, T = a["of_parts"], a["of_T_step"]
        r0 = (T / 0.2) / (a["ours_T_step"] / p["dt_ours"])
        cells = []
        for kc, kl in CFG.values():
            lo = (f["t_comp"] * kc + f["t_lat"] * kl + f["t_bw"]) / T
            hi = (f["t_comp"] * kc + f["t_lat"] + f["t_bw"]) / T
            a1, a2 = sorted((r0 * lo, r0 * hi))
            cells.append(f"{a1:.2f}–{a2:.2f}")
        print(f"| {a['p']:.0e} | {r0:.2f} | {f['t_lat'] / T * 100:.1f} % | " + " | ".join(cells) + " |")
    print()
