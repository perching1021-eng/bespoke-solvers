#!/usr/bin/env python3
"""T-019 figure: where each code's projected step time goes (share of the step), weak and strong, spec network. PROJECTED."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = Path("/home/bespoke/bespoke-solvers/docs/reports/figures/scaling-model-split.png")
d = json.loads((HERE / "projection.json").read_text())
net = d["network_spec"]
beta = net["ranks_per_node"] / net["node_bandwidth_Bps"]
R = d["results"]["B central"]

SEG = [("compute", "#257de0"), ("latency (messages, reductions)", "#f47230"),
       ("halo bytes", "#00b894"), ("all-to-all bytes", "#f2a600")]
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"

fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
for ax, kind in zip(axes, ("weak", "strong")):
    labels, xs = [], []
    x = 0
    for code, name in (("openfoam", "pimpleFoam"), ("ours", "ours (x-pencils)")):
        for r in R[code][kind]:
            T = r["T"]
            halo = r["halo_bytes"] * beta
            parts = [r["comp"], r["lat"], halo, max(r["bw"] - halo, 0.0)]
            bottom = 0.0
            for (lab, col), v in zip(SEG, parts):
                h = 100 * v / T
                ax.bar(x, h, bottom=bottom, width=0.72, color=col, edgecolor="white", linewidth=2,
                       label=lab if (x == 0 and kind == "weak") else None)
                if h >= 9:
                    ax.text(x, bottom + h / 2, f"{h:.0f}", ha="center", va="center", fontsize=8, color=TEXT)
                bottom += h
            ax.text(x, 102, f"{T:.2f} s" if T >= 1 else f"{1e3 * T:.0f} ms", ha="center", va="bottom", fontsize=8, color=TEXT2)
            labels.append(f"$10^{{{len(str(int(r['p']))) - 1}}}$")
            xs.append(x)
            x += 1
        ax.text(x - 2, -13, name, ha="center", va="top", fontsize=9, color=TEXT)
        x += 0.6
    ax.set_xticks(xs)
    ax.set_xticklabels(labels, fontsize=8, color=TEXT)
    ax.set_title(f"{kind} scaling" + (" (4 stock boxes per rank)" if kind == "weak" else " (1.67e4 stock boxes)"),
                 fontsize=10, color=TEXT, loc="left")
    ax.set_ylim(0, 112)
    ax.set_xlabel(" ", fontsize=14)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(axis="y", colors=TEXT2, labelsize=8, length=0)
    ax.tick_params(axis="x", length=0)
axes[0].set_ylabel("share of the projected step time (%)", fontsize=9, color=TEXT2)
fig.legend(loc="upper center", ncol=4, frameon=False, fontsize=8.5, bbox_to_anchor=(0.5, 1.0))
fig.text(0.01, 0.005, "PROJECTED (T-019, run record t019-projection). Network ASSUMED: 2 us per message, 3 us per reduction stage, "
         "12.5 GB/s and 48 ranks per node. Ranks p below each bar; projected step time above.", fontsize=7, color=TEXT2)
fig.tight_layout(rect=(0, 0.03, 1, 0.93))
fig.savefig(OUT, dpi=130)
print(OUT, OUT.stat().st_size)
