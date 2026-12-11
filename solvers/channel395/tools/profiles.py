#!/usr/bin/env python3
"""Compare a channel395 run with the DNS of Moser, Kim & Mansour (1999), Re_tau = 395.

Reads <run>/profiles.dat (written by build/channel395), folds the two halves of
the channel onto one wall, scales with u_tau, and writes
  <run>/summary.md     u_tau, Re_tau, U_bulk+, U_centre+, C_f, and the u+ error vs the DNS
  <run>/uplus.png      u+(y+) and the rms profiles, with the DNS and the law of the wall

    python3 tools/profiles.py run/r1 [--dns cases/channel395/reference/data] [--foam FILE]

u_tau comes from the mean driving force: in a steady channel the force on the
fluid, f * (2h) per unit wall area, balances the shear on the two walls, so
u_tau^2 = f h. (The wall-gradient value nu * u_0 / (dy/2) is reported too. It is
the viscous part of the wall stress only; in our discretisation it agrees with the
force value to ~1e-5, run record 2026-12-11-aniruddh-o006-halves-new-scheme.)

--foam DIR: pimpleFoam's folded profiles from OpenFOAM's postChannel
(graphs/<time>/ with Uf.xy, u.xy, v.xy, w.xy, uv.xy; two columns y value), and
--foam-utau: that run's own u_tau (from its mean pressure gradient, same
definition). Both codes are then scored against the DNS the same way.
"""
import argparse
import os
import sys

import numpy as np

KAPPA, B = 0.41, 5.2
BLUE, ORANGE, AQUA, GRAY, INK, INK2 = "#257de0", "#f47230", "#00b894", "#9c9c9c", "#1f1f1f", "#5c5c5c"


def read_run(path):
    hdr = {}
    with open(path) as f:
        for line in f:
            if not line.startswith("#"):
                break
            tok = line[1:].split()
            for a, b in zip(tok, tok[1:]):
                try:
                    hdr[a] = float(b)
                except ValueError:
                    pass
            if "average over" in line:
                hdr["window"] = line[1:].strip()
    d = np.loadtxt(path)
    return hdr, d


def fold(d):
    """Fold onto the lower wall. Columns: j y U V W uu vv ww uv uw vw nut."""
    y = d[:, 1]
    n = len(y)
    lo, hi = d[: n // 2], d[::-1][: n // 2]
    yw = lo[:, 1]
    sym = lambda c: 0.5 * (lo[:, c] + hi[:, c])
    anti = lambda c: 0.5 * (lo[:, c] - hi[:, c])   # v changes sign between the walls
    U, V = sym(2), anti(3)
    uu, vv, ww = sym(5) - U**2, sym(6) - V**2, sym(7) - sym(4) ** 2
    uv = anti(8) - U * V
    nut = sym(11)
    asym = np.max(np.abs(lo[:, 2] - hi[:, 2])) / np.max(np.abs(U))
    return yw, U, uu, vv, ww, uv, nut, asym


def read_dns(folder):
    m = np.loadtxt(os.path.join(folder, "chan395.means"), comments="#")
    r = np.loadtxt(os.path.join(folder, "chan395.reystress"), comments="#")
    return dict(y=m[:, 0], yp=m[:, 1], Up=m[:, 2], uu=r[:, 2], vv=r[:, 3], ww=r[:, 4], uv=r[:, 5])


def interp_log(xp, x, y):
    """Interpolate y(x) at xp, linear in log x (x > 0)."""
    return np.interp(np.log(xp), np.log(x[1:]), y[1:])


def read_foam(folder):
    def col(name):
        p = os.path.join(folder, name + ".xy")
        return np.loadtxt(p, comments="#") if os.path.exists(p) else None
    U = col("Uf")
    if U is None:
        sys.exit("no Uf.xy in " + folder)
    f = dict(y=U[:, 0], U=U[:, 1])
    for k in ("u", "v", "w", "uv"):
        c = col(k)
        if c is not None:
            f[k] = c[:, 1]
    return f


def band_errors(yp, Up, dns, Re):
    """u+ error against the DNS per region (DNS interpolated in log y+ at the given points)."""
    err = Up - interp_log(yp, dns["yp"], dns["Up"])
    rows = []
    for lo, hi, name in [(0, 5, "viscous sublayer"), (5, 30, "buffer layer"), (30, 0.2 * Re, "log layer"),
                         (0.2 * Re, 1e9, "outer layer")]:
        m = (yp >= lo) & (yp < hi)
        rows.append((name, f"{lo:.0f}–{min(hi, Re):.0f}",
                     f"{np.abs(err[m]).max():.2f} / {err[m].mean():+.2f} ({m.sum()})" if m.any() else "–"))
    return err, rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run")
    here = os.path.dirname(os.path.abspath(__file__))
    ap.add_argument("--dns", default=os.path.join(here, "..", "..", "..", "cases", "channel395", "reference", "data"))
    ap.add_argument("--foam", default=None, help="postChannel graphs folder of a pimpleFoam run")
    ap.add_argument("--foam-utau", type=float, default=None)
    a = ap.parse_args()

    hdr, d = read_run(os.path.join(a.run, "profiles.dat"))
    nu, Ubar, h = hdr["nu"], hdr["Ubar"], hdr["h"]
    ut, utw = hdr["utau_force"], hdr["utau_wall"]
    yw, U, uu, vv, ww, uv, nut, asym = fold(d)
    yp, Up = yw * ut / nu, U / ut
    Re = ut * h / nu

    dns = read_dns(a.dns) if os.path.isdir(a.dns) else None
    foam = read_foam(a.foam) if a.foam else None
    if foam is not None:
        fut = a.foam_utau if a.foam_utau else ut
        m = foam["y"] <= h
        for k in list(foam):
            foam[k] = foam[k][m]
        fyp, fUp = foam["y"] * fut / nu, foam["U"] / fut
    out = []
    out.append(f"# channel395 run `{os.path.basename(os.path.normpath(a.run))}`: u+(y+) against the DNS\n")
    out.append(f"Averages: {hdr.get('window', '?')}.\n")
    if foam is not None and not a.foam_utau:
        out.append("**pimpleFoam u_tau not given: its profile is scaled with this run's u_tau.**\n")
    Ub_p = Ubar / ut
    F = foam is not None
    def row(q, v, fv, r):
        return f"| {q} | {v} | {fv} | {r} |" if F else f"| {q} | {v} | {r} |"
    out.append("| quantity | channel395 | pimpleFoam | DNS |\n|---|---|---|---|" if F else
               "| quantity | channel395 | DNS |\n|---|---|---|")
    out.append(row("u_tau (from the driving force)", f"{ut:.5f}", f"{fut:.5f}" if F else "",
                   "0.00790 (Re_tau 395 with nu 2e-5)"))
    out.append(row("u_tau (from the wall gradient)", f"{utw:.5f}", "", ""))
    out.append(row("Re_tau = u_tau h / nu", f"{Re:.1f}", f"{fut * h / nu:.1f}" if F else "", "392.2 (MKM)"))
    if dns is not None:
        ydns = dns["y"]
        Ub_dns = np.trapezoid(dns["Up"], ydns) / ydns[-1]
        out.append(row("U_bulk+ = Ubar / u_tau", f"{Ub_p:.2f}", f"{Ubar / fut:.2f}" if F else "", f"{Ub_dns:.2f}"))
        out.append(row(f"U+ at the last cell, y/h = {yw[-1] / h:.3f}", f"{Up[-1]:.2f}", f"{fUp[-1]:.2f}" if F else "",
                       f"{np.interp(yw[-1] / h, ydns, dns['Up']):.2f} (centreline {dns['Up'][-1]:.2f})"))
        out.append(row("C_f = 2 (u_tau / Ubar)^2", f"{2 / Ub_p**2:.3e}", f"{2 * (fut / Ubar)**2:.3e}" if F else "",
                       f"{2 / Ub_dns**2:.3e}"))
        err, rows = band_errors(yp, Up, dns, Re)
        if F:
            ferr, frows = band_errors(fyp, fUp, dns, Re)
        out.append("\nError in u+ against the DNS at each code's cell centres (DNS interpolated in log y+), "
                   "as max |error| / mean error (cells):\n")
        out.append("| region | y+ range | channel395 | pimpleFoam |\n|---|---|---|---|" if F else
                   "| region | y+ range | channel395 |\n|---|---|---|")
        for n, (name, rng, txt) in enumerate(rows):
            out.append(f"| {name} | {rng} | {txt} | {frows[n][2]} |" if F else f"| {name} | {rng} | {txt} |")
        out.append(f"\nOverall, channel395: max |Δu+| = {np.abs(err).max():.2f} at y+ = "
                   f"{yp[np.argmax(np.abs(err))]:.1f}; rms Δu+ = {np.sqrt(np.mean(err**2)):.2f}.")
        if F:
            out.append(f"Overall, pimpleFoam: max |Δu+| = {np.abs(ferr).max():.2f} at y+ = "
                       f"{fyp[np.argmax(np.abs(ferr))]:.1f}; rms Δu+ = {np.sqrt(np.mean(ferr**2)):.2f}.")
    # Momentum balance: total shear stress should be u_tau^2 (1 - y/h) in a converged run.
    dUdy = np.gradient(U, yw)
    tau = -uv + (nu + nut) * dUdy
    bal = np.max(np.abs(tau / ut**2 - (1 - yw / h)))
    out.append(f"\nChecks (channel395): total shear stress −u'v' + (nu + nu_t) dU/dy vs u_tau² (1 − y/h): max "
               f"deviation {bal:.3f} u_tau² (statistical convergence; 0 when fully converged). "
               f"Lower/upper half asymmetry of U: {asym:.3f} of max U. "
               f"Mean nu_t / nu: max {nut.max() / nu:.2f} at y+ = {yp[np.argmax(nut)]:.0f}.")
    out.append("\nThe rms values are the resolved part only (LES), in both codes: the DNS includes all scales.")
    text = "\n".join(out) + "\n"
    with open(os.path.join(a.run, "summary.md"), "w") as f:
        f.write(text)
    print(text)

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib missing: no plot")
        return
    plt.rcParams.update({"font.size": 9, "axes.edgecolor": GRAY, "axes.labelcolor": INK, "xtick.color": INK2,
                         "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False})
    fig = plt.figure(figsize=(11, 4.6), constrained_layout=True)
    gs = fig.add_gridspec(2, 3, width_ratios=[1.6, 1, 1])
    ax = fig.add_subplot(gs[:, 0])
    y1 = np.logspace(-1, np.log10(15), 50)
    y2 = np.logspace(np.log10(8), np.log10(450), 50)
    ax.plot(y1, y1, color=GRAY, lw=1, ls="--")
    ax.plot(y2, np.log(y2) / KAPPA + B, color=GRAY, lw=1, ls="--")
    ax.text(1.4, 0.55, "u+ = y+", color=INK2, fontsize=8)
    ax.text(60, 13.0, "u+ = ln(y+)/0.41 + 5.2", color=INK2, fontsize=8)
    if dns is not None:
        ax.plot(dns["yp"][1:], dns["Up"][1:], color=ORANGE, lw=2, label="DNS, Moser–Kim–Mansour (Re_tau 392)")
    if F:
        ax.plot(fyp, fUp, color=AQUA, lw=2, marker="s", ms=4, mec="white", mew=0.8,
                label=f"pimpleFoam, same mesh (Re_tau {fut * h / nu:.0f})" + ("" if a.foam_utau else ", u_tau of channel395"))
    ax.plot(yp, Up, color=BLUE, lw=2, marker="o", ms=4, mfc=BLUE, mec="white", mew=0.8, label=f"channel395, this solver (Re_tau {Re:.0f})")
    ax.set_xscale("log")
    ax.set_xlim(0.5, 500)
    ax.set_ylim(0, 24)
    ax.set_xlabel("y+")
    ax.set_ylabel("u+")
    ax.grid(True, which="major", color="#e6e6e6", lw=0.6)
    ax.set_title("Mean velocity in wall units", loc="left", color=INK)
    ax.legend(frameon=False, loc="upper left")
    ax.text(0.98, 0.03, "rms panels: resolved part only (LES);\nthe DNS has all scales", transform=ax.transAxes,
            ha="right", va="bottom", color=INK2, fontsize=7)
    panels = [("u' rms +", np.sqrt(np.maximum(uu, 0)) / ut, "uu", "u", True),
              ("v' rms +", np.sqrt(np.maximum(vv, 0)) / ut, "vv", "v", True),
              ("w' rms +", np.sqrt(np.maximum(ww, 0)) / ut, "ww", "w", True),
              ("−u'v' +", -uv / ut**2, "uv", "uv", False)]
    for n, (lab, val, key, fkey, rms) in enumerate(panels):
        axp = fig.add_subplot(gs[n // 2, 1 + n % 2])
        if dns is not None:
            dv = np.sqrt(dns[key]) if rms else -dns[key]
            axp.plot(dns["y"], dv, color=ORANGE, lw=2)
        if F and fkey in foam:
            fv = foam[fkey] / fut if rms else -foam[fkey] / fut**2
            axp.plot(foam["y"] / h, fv, color=AQUA, lw=2, marker="s", ms=3, mec="white", mew=0.5)
        axp.plot(yw / h, val, color=BLUE, lw=2, marker="o", ms=3, mec="white", mew=0.5)
        axp.set_xlim(0, 1)
        axp.set_ylim(bottom=0)
        axp.set_title(lab, loc="left", color=INK, fontsize=9)
        axp.grid(True, color="#e6e6e6", lw=0.6)
        if n >= 2:
            axp.set_xlabel("y / h")
    fig.savefig(os.path.join(a.run, "uplus.png"), dpi=150)
    print("wrote", os.path.join(a.run, "uplus.png"))


if __name__ == "__main__":
    sys.exit(main())
