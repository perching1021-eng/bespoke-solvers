"""Plots for the supporting notes. Usage: python3 plot_async.py OUT
Reads OUT/results/async_sim.csv (written by async_sim.py OUT) or, failing that,
OUT/async_sim.csv (the shipped copy). Writes OUT/figures/."""
import collections
import csv
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

out = sys.argv[1] if len(sys.argv) > 1 else "."
os.makedirs(os.path.join(out, "figures"), exist_ok=True)

SER = ["#257de0", "#f47230", "#00b894", "#f2a600"]   # validated categorical order
MK = ["o", "s", "^", "D"]
TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "font.size": 9, "axes.edgecolor": TXT2, "axes.labelcolor": TXT,
    "xtick.color": TXT2, "ytick.color": TXT2, "axes.spines.top": False,
    "axes.spines.right": False, "legend.frameon": False, "lines.linewidth": 1.5,
    "lines.markersize": 5,
})

csv_path = os.path.join(out, "results", "async_sim.csv")
if not os.path.exists(csv_path):
    csv_path = os.path.join(out, "async_sim.csv")
data = collections.defaultdict(list)
for r in csv.DictReader(open(csv_path)):
    data[(r["experiment"], round(float(r["p0_or_kbar"]), 3))].append(
        (int(r["N"]), float(r["mean_abs_err"])))


def series(exp, key):
    v = sorted(data[(exp, key)])
    return np.array([a for a, _ in v]), np.array([b for _, b in v])


def refline(ax, N, e0, p, label):
    N = np.asarray(N, float)
    y = e0 * (N / N[0]) ** (-p)
    ax.plot(N, y, ls="--", lw=1, color=TXT2)
    ax.annotate(label, (N[-1], y[-1]), textcoords="offset points", xytext=(4, 0),
                color=TXT2, fontsize=8, va="center")


def finish(ax, title):
    ax.set_xscale("log", base=2)
    ax.set_yscale("log")
    ax.set_xlabel("grid points $N$")
    ax.set_ylabel(r"$\langle\overline{|E|}\rangle$")
    ax.set_title(title, color=TXT, fontsize=9, loc="left")
    ax.grid(True, which="major", color=GRID, lw=0.6)
    ax.set_axisbelow(True)


def label_end(ax, N, e, text, color, dy=0):
    ax.annotate(text, (N[-1], e[-1]), textcoords="offset points", xytext=(5, dy),
                color=TXT, fontsize=8, va="center")
    ax.plot([], [])  # keep color cycle untouched


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(out, "figures", name + ".pdf"))
    fig.savefig(os.path.join(out, "figures", name + ".png"), dpi=160)
    plt.close(fig)


# Fig 1: fixed P (Exp A) and fixed N/P (Exp B) side by side
fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.9))
ax = axs[0]
for j, p0 in enumerate([1.0, 0.6, 0.3, 0.0]):
    N, e = series("A_fixedP_std", p0)
    ax.plot(N, e, marker=MK[j], color=SER[j], label=f"$p_0={p0:g}$")
refline(ax, [64, 1024], 3e-2, 2, "slope $-2$")
refline(ax, [64, 1024], 6e-2, 1, "slope $-1$")
finish(ax, "(a) fixed $P=8$, standard scheme")
ax.legend(fontsize=8, loc="lower left")
ax.set_xlim(24, 3000)
ax = axs[1]
for j, p0 in enumerate([1.0, 0.3, 0.0]):
    N, e = series("B_fixedNoverP_std", p0)
    ax.plot(N, e, marker=MK[[0, 2, 3][j]], color=SER[[0, 2, 3][j]], label=f"$p_0={p0:g}$")
finish(ax, "(b) fixed $N/P=16$ (weak scaling)")
ax.legend(fontsize=8, loc="lower left")
ax.set_xlim(24, 1500)
save(fig, "fig_accuracy_loss")

# Fig 2: order recovery
fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.9))
ax = axs[0]
for j, p0 in enumerate([1.0, 0.3, 0.0]):
    N, e = series("C_fixedP_rightonly_at", p0)
    ax.plot(N, e, marker=MK[[0, 2, 3][j]], color=SER[[0, 2, 3][j]], label=f"AT, $p_0={p0:g}$")
N, e = series("C_fixedP_rightonly_std", 0.0)
ax.plot(N, e, marker=MK[1], color=SER[1], label="standard, $p_0=0$")
refline(ax, [64, 1024], 2.5e-2, 2, "$-2$")
refline(ax, [64, 1024], 5e-2, 1, "$-1$")
finish(ax, "(a) AT scheme Eq. (77), delays on right side only")
ax.legend(fontsize=7.5, loc="lower left")
ax.set_xlim(24, 3000)
ax = axs[1]
N, e = series("D_fixedP_std_dtcubic", 1.0)
ax.plot(N, e, marker=MK[0], color=SER[0], label=r"standard, $\Delta t\sim\Delta x^3$, $p_0=1$")
N, e = series("D_fixedP_std_dtcubic", 0.0)
ax.plot(N, e, marker=MK[3], color=SER[3], label=r"standard, $\Delta t\sim\Delta x^3$, $p_0=0$")
N, e = series("C2_fixedP_bothsides_at", 1.0)
ax.plot(N, e, marker=MK[2], color=SER[2], label="AT on both sides, $p_0=1$")
N, e = series("C2_fixedP_bothsides_at", 0.0)
ax.plot(N, e, marker=MK[1], color=SER[1], label="AT on both sides, $p_0=0$")
refline(ax, [64, 1024], 2.0e-2, 2, "$-2$")
finish(ax, r"(b) small $\Delta t$ works; two-sided AT does not")
ax.legend(fontsize=7.0, loc="lower left")
ax.set_xlim(24, 3000)
save(fig, "fig_order_recovery")

# Fig 3: error vs mean delay (Exp E)
fig, ax = plt.subplots(figsize=(3.4, 2.7))
pts = sorted((k[1], v[0][1]) for k, v in data.items() if k[0] == "E_meandelay_std")
kb = np.array([a for a, _ in pts])
ee = np.array([b for _, b in pts])
ax.plot(kb, ee, ls="none", marker="o", color=SER[0], label="simulations")
fit = np.polyfit(kb, ee, 1)
xx = np.linspace(0, kb.max() * 1.05, 50)
ax.plot(xx, np.polyval(fit, xx), color=TXT2, lw=1, ls="--", label="linear fit")
ax.set_xlabel(r"mean delay $\overline{\tilde k}$")
ax.set_ylabel(r"$\langle\overline{|E|}\rangle$ at $N=512$, $P=8$")
ax.grid(True, color=GRID, lw=0.6)
ax.set_axisbelow(True)
ax.legend(fontsize=8)
ax.set_xlim(0, None)
ax.set_ylim(0, None)
save(fig, "fig_mean_delay")
print("intercept/slope", fit)
