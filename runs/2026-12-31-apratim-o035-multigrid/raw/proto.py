#!/usr/bin/env python3
"""O-035: conjugate gradients on the solver's own pressure problems, with the present preconditioner and with one multigrid V-cycle.

Problem: div(k grad x) = f on nx x ny cells; k = 1/rho on faces; zero flux at the west and east walls, x = 0 on the south and north faces.
Solved as A x = b with A = -div(k grad), b = -f. Arrays are [y, x]; kx is [ny, nx+1], ky is [ny+1, nx]."""
import glob
import sys

import numpy as np

HERE = "REPO/results/o035/".replace("REPO", __file__.split("/results/")[0])


def load(case, time):
    """rx, ry, f, dt of one saved problem, put together from the ranks' files."""
    parts = []
    for name in glob.glob(f"{HERE}prob/{case}/{time}.*"):
        if not name.rsplit(".", 1)[1].isdigit() or name.rsplit("/", 1)[1].rsplit(".", 1)[0] != time:
            continue
        a = np.fromfile(name)
        NX, NY, x0, y0, nx, ny = (int(v) for v in a[:6])
        m = (nx + 1) * (ny + 1)
        parts.append((NX, NY, x0, y0, nx, ny, a[6], a[8:8 + m].reshape(ny + 1, nx + 1), a[8 + m:8 + 2 * m].reshape(ny + 1, nx + 1), a[8 + 2 * m:].reshape(ny, nx)))
    NX, NY = parts[0][:2]
    kx, ky, f = np.full((NY, NX + 1), np.nan), np.full((NY + 1, NX), np.nan), np.full((NY, NX), np.nan)
    for _, _, x0, y0, nx, ny, dt, a, b, c in parts:
        kx[y0:y0 + ny, x0:x0 + nx + 1] = a[:ny]
        ky[y0:y0 + ny + 1, x0:x0 + nx] = b[:, :nx]
        f[y0:y0 + ny, x0:x0 + nx] = c
    assert not (np.isnan(kx).any() or np.isnan(ky).any() or np.isnan(f).any()), (case, time)
    return kx, ky, f, parts[0][6]


class Level:
    def __init__(self, kx, ky, dx, dy):
        self.dx, self.dy = dx, dy
        self.w, self.e = kx[:, :-1] / dx**2, kx[:, 1:] / dx**2
        self.w, self.e = self.w.copy(), self.e.copy()
        self.w[:, 0] = 0
        self.e[:, -1] = 0
        self.s, self.n = ky[:-1] / dy**2, ky[1:] / dy**2
        self.diag = self.w + self.e + self.s + self.n
        self.diag[0] += self.s[0]                       # the ghost is minus the cell
        self.diag[-1] += self.n[-1]
        self.kx, self.ky = kx, ky
        self.ny, self.nx = self.diag.shape
        j, i = np.indices(self.diag.shape)
        self.red = (i + j) % 2 == 0

    def off(self, x):
        """Sum over the neighbours, ghosts left to the diagonal."""
        y = np.zeros_like(x)
        y[:, 1:] += self.w[:, 1:] * x[:, :-1]
        y[:, :-1] += self.e[:, :-1] * x[:, 1:]
        y[1:] += self.s[1:] * x[:-1]
        y[:-1] += self.n[:-1] * x[1:]
        return y

    def A(self, x):
        return self.diag * x - self.off(x)


def coarse(l, cx, cy, mean):
    """The next level: faces of the coarse cells, conductivity averaged along the face; across it the mean of the resistances ('series') or the face alone."""
    kx, ky = l.kx, l.ky
    if mean == "series" and cx == 2:
        r = 1 / kx
        a = r.copy()
        a[:, 1:-1] = 0.5 * r[:, 1:-1] + 0.25 * (r[:, :-2] + r[:, 2:])
        kx = 1 / a
    if mean == "series" and cy == 2:
        r = 1 / ky
        a = r.copy()
        a[1:-1] = 0.5 * r[1:-1] + 0.25 * (r[:-2] + r[2:])
        ky = 1 / a
    kx, ky = kx[:, ::cx], ky[::cy]
    if cy == 2:
        kx = 0.5 * (kx[::2] + kx[1::2])
    if cx == 2:
        ky = 0.5 * (ky[:, ::2] + ky[:, 1::2])
    return Level(kx, ky, l.dx * cx, l.dy * cy)


def lines(ny, nx, dx, dy, kx=1.0, ky=1.0):
    """The present preconditioner: constant coefficients, cosine transform in x, tridiagonal in y. Returns the solve."""
    i, k = np.arange(nx), np.arange(nx)[:, None]
    C = np.cos(np.pi * k * (2 * i + 1) / (2 * nx)) * np.sqrt(2 / nx)
    C[0] /= np.sqrt(2)
    lam = kx * (2 / dx * np.sin(np.pi * np.arange(nx) / (2 * nx)))**2
    o = ky / dy**2
    d = np.empty((ny, nx))
    d[:] = lam + 2 * o
    d[0] += o
    d[-1] += o
    piv, low = np.empty_like(d), np.zeros_like(d)
    piv[0] = 1 / d[0]
    for j in range(1, ny):
        low[j] = o * piv[j - 1]
        piv[j] = 1 / (d[j] - low[j] * o)

    def solve(r):
        y = r @ C.T
        for j in range(1, ny):
            y[j] += low[j] * y[j - 1]
        y[-1] *= piv[-1]
        for j in range(ny - 2, -1, -1):
            y[j] = (y[j] + o * y[j + 1]) * piv[j]
        return y @ C
    return solve


def interp1(e, axis, odd):
    """Cell-centred linear interpolation by 2 along an axis: 3/4 of the own coarse cell, 1/4 of the nearer neighbour; the ghost is minus (odd) or plus the cell."""
    e = np.moveaxis(e, axis, 0)
    g = np.concatenate([(-e[:1] if odd else e[:1]), e, (-e[-1:] if odd else e[-1:])])
    out = np.empty((2 * e.shape[0],) + e.shape[1:])
    out[::2] = 0.75 * e + 0.25 * g[:-2]
    out[1::2] = 0.75 * e + 0.25 * g[2:]
    return np.moveaxis(out, 0, axis)


def restrict1(r, axis, odd):
    """Half the transpose of interp1."""
    r = np.moveaxis(r, axis, 0)
    a, b = r[::2], r[1::2]
    out = 0.75 * (a + b)
    out[1:] += 0.25 * b[:-1]
    out[:-1] += 0.25 * a[1:]
    s = -1 if odd else 1
    out[0] += s * 0.25 * a[0]
    out[-1] += s * 0.25 * b[-1]
    return np.moveaxis(0.5 * out, 0, axis)


def pairs(l, omega):
    """Cheap bottom: one Jacobi sweep, a direct solve on 2 x 2 groups of cells (an odd last column stays alone), one Jacobi sweep.
    25 x 20 cells give 13 x 10 unknowns: banded, about 5000 operations per solve and 13000 to factor. Here simply inverted."""
    X, Y = np.arange(l.nx) // 2, np.arange(l.ny) // 2
    mx, my = X[-1] + 1, Y[-1] + 1
    cx = np.array([X.tolist().count(k) for k in range(mx)])
    M = np.zeros((my * mx, my * mx))

    def link(a, b, v):
        M[a, a] += v
        if b is not None:
            M[b, b] += v
            M[a, b] -= v
            M[b, a] -= v
    for j in range(l.ny):
        for i in range(l.nx):
            a = Y[j] * mx + X[i]
            if i + 1 < l.nx and X[i + 1] != X[i]:
                link(a, Y[j] * mx + X[i + 1], l.e[j, i] * 2 / (cx[X[i]] + cx[X[i + 1]]))     # conductance over the longer distance
            if j + 1 < l.ny and Y[j + 1] != Y[j]:
                link(a, Y[j + 1] * mx + X[i], l.n[j, i] / 2)
            if j == 0:
                link(a, None, 2 * l.s[0, i] / 2)
            if j == l.ny - 1:
                link(a, None, 2 * l.n[-1, i] / 2)
    inv = np.linalg.inv(M)
    G = (Y[:, None] * mx + X[None, :]).ravel()

    def solve(b):
        x = omega * b / l.diag
        r = (b - l.A(x)).ravel()
        x = x + (inv @ np.bincount(G, r, mx * my))[G].reshape(b.shape)
        return x + omega * (b - l.A(x)) / l.diag
    return solve


class Multigrid:
    """One symmetric V-cycle. smoother: 'jacobi' or 'rb' (red-black Gauss-Seidel, black-red on the way up); nu sweeps each way; transfer: 'linear' or 'const'.
    x is coarsened alone while its cells are much narrower than those in y. bottom: 'exact' (dense, variable), 'lines' (constant coefficients)."""

    def __init__(self, kx, ky, dx, dy, smoother="jacobi", nu=1, transfer="linear", mean="series", bottom="exact", floor=25, omega=0.8):
        self.smoother, self.nu, self.transfer, self.omega = smoother, nu, transfer, omega
        self.levels, self.steps = [Level(kx, ky, dx, dy)], []
        while True:
            l = self.levels[-1]
            cx = 2 if l.nx % 2 == 0 and l.nx > floor and l.dx < 1.5 * l.dy else 1
            cy = 2 if l.ny % 2 == 0 and l.ny > 0.8 * floor and l.dy < 1.5 * l.dx else 1
            if cx == cy == 1:
                break
            self.steps.append((cx, cy))
            self.levels.append(coarse(l, cx, cy, mean))
        l = self.levels[-1]
        if bottom == "exact":
            n = l.nx * l.ny
            M = np.array([l.A(e.reshape(l.ny, l.nx)).ravel() for e in np.eye(n)])
            inv = np.linalg.inv(0.5 * (M + M.T))
            self.bottom = lambda r: (inv @ r.ravel()).reshape(r.shape)
        elif bottom == "pairs":
            self.bottom = pairs(l, omega)
        else:
            self.bottom = lines(l.ny, l.nx, l.dx, l.dy, l.kx.mean(), l.ky.mean())

    def smooth(self, l, x, b, down):
        for _ in range(self.nu):
            if self.smoother == "jacobi":
                x = self.omega * b / l.diag if x is None else x + self.omega * (b - l.A(x)) / l.diag
            else:
                if x is None:
                    x = np.zeros_like(b)
                for c in ((l.red, ~l.red) if down else (~l.red, l.red)):
                    x = np.where(c, (b + l.off(x)) / l.diag, x)
        return x

    def __call__(self, b, k=0):
        l = self.levels[k]
        if k == len(self.steps):
            return self.bottom(b)
        cx, cy = self.steps[k]
        x = self.smooth(l, None, b, True)
        r = b - l.A(x)
        if self.transfer == "linear":
            if cx == 2:
                r = restrict1(r, 1, False)
            if cy == 2:
                r = restrict1(r, 0, True)
            e = self(r, k + 1)
            if cy == 2:
                e = interp1(e, 0, True)
            if cx == 2:
                e = interp1(e, 1, False)
        else:
            if cx == 2:
                r = 0.5 * (r[:, ::2] + r[:, 1::2])
            if cy == 2:
                r = 0.5 * (r[::2] + r[1::2])
            e = self(r, k + 1)
            if cy == 2:
                e = np.repeat(e, 2, 0)
            if cx == 2:
                e = np.repeat(e, 2, 1)
        return self.smooth(l, x + e, b, False)


def cg(A, M, b, stop):
    """Residual norms after 0, 1, ... iterations, until `stop`."""
    x, r, d, rz0 = np.zeros_like(b), b.copy(), 0, 1
    out = [np.sqrt((r * r).sum())]
    while out[-1] > stop and len(out) < 100:
        z = M(r)
        rz = (r * z).sum()
        d = z + (rz / rz0 if len(out) > 1 else 0) * d
        rz0 = rz
        q = A(d)
        a = rz / (d * q).sum()
        x += a * d
        r -= a * q
        out.append(np.sqrt((r * r).sum()))
    return out


def count(hist, limit):
    """Iterations until the residual is at or below the limit."""
    return next((k for k, v in enumerate(hist) if v <= limit), -1)


def problem(case, time):
    kx, ky, f, dt = load(case, time)
    ny, nx = f.shape
    return kx, ky, 0.02 / nx, 0.02 / ny, -f, dt


def self_test():
    rng = np.random.default_rng(1)
    kx, ky = np.ones((40, 101)), np.ones((41, 100))
    l = Level(kx, ky, 2e-4, 5e-4)
    b = rng.standard_normal((40, 100))
    x = lines(40, 100, 2e-4, 5e-4)(b)
    assert abs(l.A(x) - b).max() < 1e-9, "line solve is exact for constant coefficients"
    kx, ky = 1 + 6 * rng.random((40, 101)), 1 + 6 * rng.random((41, 100))
    l = Level(kx, ky, 2e-4, 5e-4)
    c = rng.standard_normal((40, 100))
    assert abs((b * l.A(c)).sum() / (c * l.A(b)).sum() - 1) < 1e-12, "A symmetric"
    for axis, odd in ((0, True), (1, False)):
        e = rng.standard_normal((20, 100) if axis == 0 else (40, 50))
        assert abs((interp1(e, axis, odd) * b).sum() - 2 * (e * restrict1(b, axis, odd)).sum()) < 1e-10, "transfers are transposes"
    for s in ("jacobi", "rb"):
        for t in ("linear", "const"):
            for bottom in ("exact", "lines", "pairs"):
                M = Multigrid(kx, ky, 2e-4, 5e-4, s, 1, t, bottom=bottom)
                assert abs((b * M(c)).sum() / (c * M(b)).sum() - 1) < 1e-9, ("V-cycle symmetric", s, t)
                assert (b * M(b)).sum() > 0
    print("self-test: passed")


if __name__ == "__main__":
    self_test()
    kinds = {"lines (today)": None, "V jacobi 1+1, bottom pairs": dict(bottom="pairs"), "V jacobi 2+2, bottom pairs": dict(nu=2, bottom="pairs"), "V jacobi 1+1": dict(), "V jacobi 2+2": dict(nu=2), "V red-black 1+1": dict(smoother="rb"), "V red-black 1+1 const": dict(smoother="rb", transfer="const"),
             "V jacobi const": dict(transfer="const"), "V red-black, face mean": dict(smoother="rb", mean="face"), "V red-black, bottom lines": dict(smoother="rb", bottom="lines")}
    for case in sys.argv[1:]:
        for name in sorted({f.rsplit("/", 1)[1].rsplit(".", 1)[0] for f in glob.glob(f"{HERE}prob/{case}/*.0")}, key=float):
            kx, ky, dx, dy, b, dt = problem(case, name)
            l = Level(kx, ky, dx, dy)
            size, n = np.sqrt((b * b).sum()), np.sqrt(b.size)
            low = 1e-3 / dt * n                          # A-079: rms error of the velocity divergence 1e-3 1/s
            print(f"{case} t {name} dt {dt:.2e} density ratio {kx.max() / kx.min():.1f}, rms divergence before the solve {size / n * dt:.2e} 1/s; iterations: relative 1e-3 | or absolute 1e-3 1/s | mean factor to 1e-8")
            for kind, o in kinds.items():
                M = lines(*b.shape, dx, dy) if o is None else Multigrid(kx, ky, dx, dy, **o)
                h = cg(l.A, M, b, 1e-8 * size)
                print(f"   {kind:28s} {count(h, 1e-3 * size):3d} | {count(h, max(1e-3 * size, low)):3d} | {(h[-1] / h[0])**(1 / (len(h) - 1)):.3f}", flush=True)
