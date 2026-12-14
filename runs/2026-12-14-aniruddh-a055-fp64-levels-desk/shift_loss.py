"""ITEM 3 desk analysis: where does the FP32 multigrid lose the x-z shift of the y-line operator?

The FP32 cycle's residual uses bj = float(b[j] + diag), diag = -2 (cx + cz), cx = 1/hx^2, cz = 1/hz^2 on that level
(poisson_mg.cpp residual()/residualRow). If float(b[j] + diag) == float(b[j]) for some j, that row's shift is lost.
Weak scaling (spec projection.weak_boxes_per_rank 4): 4 p stock boxes (4 x 2 in x, z), arranged Nb x Nb with Nb = 2 sqrt(p)
(square in boxes; ASSUMPTION), so Lx = 8 sqrt(p), Lz = 4 sqrt(p). The hierarchy is PoissonMG's 1-rank rule (nextFactors: factors 2, 3,
up to 7 while > 64 x-z cells, aniso 2). The coarsest level is solved in FP64 (coarseSolve), so only the other levels count.
Usage: python3 shift_loss.py   (pure Python + numpy float32 via struct; no solver run)
"""
import math
import struct


def f32(v):
    return struct.unpack("f", struct.pack("f", v))[0]


def graded(n, ratio):
    if ratio < 0:
        ratio = 1.0 / (-ratio)
    if ratio == 1.0:
        return [i / n for i in range(n + 1)]
    lam = ratio ** (1.0 / (n - 1))
    s = [lam ** i for i in range(n)]
    tot = sum(s)
    out, acc = [0.0], 0.0
    for v in s:
        acc += v
        out.append(acc / tot)
    return out


def ycoeffs(ny, ratio=10.7028, ly=2.0):
    h = ly / 2
    y = [f * h for f in graded(ny // 2, ratio)] + [h + f * (ly - h) for f in graded(ny // 2, -ratio)][1:]
    w = [y[i + 1] - y[i] for i in range(ny)]
    c = [(y[i] + y[i + 1]) / 2 for i in range(ny)]
    delta = [None] + [1.0 / (c[f] - c[f - 1]) for f in range(1, ny)] + [None]
    a = [delta[j] / w[j] if j > 0 else 0.0 for j in range(ny)]
    cc = [delta[j + 1] / w[j] if j < ny - 1 else 0.0 for j in range(ny)]
    b = [-(a[j] + cc[j]) for j in range(ny)]
    return b


def smallest_factor(n, mx):
    if n <= 1:
        return 1
    for f in (2, 3, 5, 7):
        if f <= mx and n % f == 0:
            return f
    return 1


def levels(Nx, Nz, hx, hz, aniso=2.0, mx=3):
    out = [(Nx, Nz, hx, hz)]
    while True:
        fx, fz = smallest_factor(Nx, mx), smallest_factor(Nz, mx)
        if fx == 1 and fz == 1 and Nx * Nz > 64:
            fx, fz = smallest_factor(Nx, 7), smallest_factor(Nz, 7)
        if fx == 1 and fz == 1:
            return out
        hmin = min([h for f, h in ((fx, hx), (fz, hz)) if f > 1])
        fx = fx if (fx > 1 and hx < aniso * hmin * (1 + 1e-12)) else 1
        fz = fz if (fz > 1 and hz < aniso * hmin * (1 + 1e-12)) else 1
        Nx //= fx; Nz //= fz; hx *= fx; hz *= fz
        out.append((Nx, Nz, hx, hz))


def lost_rows(b, hx, hz):
    diag = -2.0 * (1.0 / hx ** 2 + 1.0 / hz ** 2)
    return [j for j in range(len(b)) if f32(b[j] + diag) == f32(b[j])], diag


def analyse(p, box=(40, 48), ny=50, k=None):
    nb = 2.0 * math.sqrt(p)
    Lx, Lz = 4.0 * nb, 2.0 * nb
    # k boxes per direction on the emulated mesh (None: the real count, rounded to an integer)
    kb = k or max(1, round(nb))
    Nx, Nz = box[0] * kb, box[1] * kb
    b = ycoeffs(ny)
    lv = levels(Nx, Nz, Lx / Nx, Lz / Nz)
    rows = []
    for l, (nx, nz, hx, hz) in enumerate(lv[:-1]):   # the coarsest is FP64
        lost, diag = lost_rows(b, hx, hz)
        rows.append((l, nx, nz, hx, hz, diag, min(abs(diag / v) for v in b), len(lost)))
    return Lx, Lz, lv, rows


def first_loss_p(ny, box=(40, 48), k=8):
    lo, hi = 1.0, 1e7
    def bad(p):
        return any(r[7] > 0 for r in analyse(p, box, ny, k)[3])
    if not bad(hi):
        return None
    for _ in range(80):
        mid = math.sqrt(lo * hi)
        lo, hi = (lo, mid) if bad(mid) else (mid, hi)
    return hi


if __name__ == "__main__":
    for ny in (50, 76):
        b = ycoeffs(ny)
        print(f"Ny {ny}: |b_j| min {min(abs(v) for v in b):.4g}, max {max(abs(v) for v in b):.4g}")
        for box in ((40, 48), (60, 48), (60, 90)):
            print(f"  box {box[0]}x{ny}x{box[1]}: first p with a lost shift on an FP32 level (emulation k=8): {first_loss_p(ny, box)}")
        for p in (1e3, 1504, 1e4, 1e5, 1e6):
            Lx, Lz, lv, rows = analyse(p, (40, 48), ny, k=8)
            worst = min(rows, key=lambda r: r[6])
            nlost = sum(r[7] > 0 for r in rows)
            print(f"  p {p:>9.0f}: Lx {Lx:8.1f} Lz {Lz:8.1f}; emulated mesh {lv[0][0]}x{ny}x{lv[0][1]}, {len(lv)} levels, coarsest "
                  f"{lv[-1][0]}x{lv[-1][1]}; min |diag/b| on FP32 levels {worst[6]:.2e} (level {worst[0]}, {worst[1]}x{worst[2]}); "
                  f"FP32 levels with lost rows: {nlost} (rows lost on the worst: {max(r[7] for r in rows)})")
