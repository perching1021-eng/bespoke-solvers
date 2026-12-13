# Python port of PoissonMG::spanRatio / nextFactors (poisson_mg.cpp) and A-028's pickMgGrid, to set test_procgrid's expectations.
def sf(n, mf):
    if n <= 1: return 1
    for f in (2, 3, 5, 7):
        if f <= mf and n % f == 0: return f
    return 1
def nf(Nx, Nz, hx, hz, aniso=2.0, mf=3):
    fx, fz = sf(Nx, mf), sf(Nz, mf)
    if fx == 1 and fz == 1 and Nx * Nz > 64: fx, fz = sf(Nx, 7), sf(Nz, 7)
    if fx == 1 and fz == 1: return 1, 1
    hmin = 1e300
    if fx > 1: hmin = min(hmin, hx)
    if fz > 1: hmin = min(hmin, hz)
    fx = fx if (fx > 1 and hx < aniso * hmin * (1 + 1e-12)) else 1
    fz = fz if (fz > 1 and hz < aniso * hmin * (1 + 1e-12)) else 1
    return fx, fz
def gs(p, n, f):
    for g in range(2, p):
        if p % g == 0 and (n * g) % f == 0: return g
    return p
def span(Nx, Nz, dx, dz, px, pz):
    if Nx % px or Nz % pz: return 0.0
    p = px * pz; nx, nz = Nx // px, Nz // pz; s = i = 0.0
    while True:
        c = Nx * Nz; s += c / (px * pz); i += c / p
        fx, fz = nf(Nx, Nz, dx, dz)
        if fx == 1 and fz == 1: break
        gx = gs(px, nx, fx) if nx % fx else 1; gz = gs(pz, nz, fz) if nz % fz else 1
        px //= gx; pz //= gz; nx = nx * gx // fx; nz = nz * gz // fz; Nx //= fx; Nz //= fz; dx *= fx; dz *= fz
    return s / i
def pick(np_, Nx, Nz, dx, dz, r0=14):
    out = []
    for px in range(1, np_ + 1):
        if np_ % px == 0 and Nx % px == 0 and Nz % (np_ // px) == 0:
            pz = np_ // px; sp = span(Nx, Nz, dx, dz, px, pz)
            out.append((sp * (1 + r0 / (Nx / px)), px, pz, round(sp, 4)))
    return sorted(out)
assert abs(span(60, 90, 3.0, 1.0, 2, 2) - 1.3988) < 1e-3 and abs(span(60, 90, 3.0, 1.0, 4, 1) - 1.0867) < 1e-3
assert abs(span(120, 180, 3.0, 1.0, 1, 4) - 1.5764) < 1e-3 and abs(span(60, 90, 3.0, 1.0, 1, 2) - 1.3757) < 1e-3
for (Nx, Nz) in ((60, 90), (120, 180), (240, 360), (40, 30)):
    for np_ in (2, 4, 5, 8):
        r = pick(np_, Nx, Nz, 3.0 if (Nx, Nz) != (40, 30) else 4/40/(2/30) , 1.0)
        if r: print(Nx, Nz, "np", np_, "->", [(f"{px}x1x{pz}", sp, round(t, 3)) for t, px, pz, sp in r])

def halo(Nx, Ny, Nz, px, pz, alpha=2e-6, beta=48/12.5e9, ex_h=48, levels=5):
    sx, sy, sz = Nx / px, Ny, Nz / pz
    nX = 2.0 if px > 1 else 0.0; nZ = 2.0 if pz > 1 else 0.0
    bX = 8 * nX * (10 * (sy + 2) * sz + 12 * sy * sz); bZ = 8 * nZ * (10 * (sx + 2) * (sy + 2) + 12 * sx * sy)
    mgB = 8 * ex_h * 4 / 3 * (nX * sy * sz + nZ * (sx + 2) * sy)
    return alpha * (10 + ex_h * levels) * (nX + nZ) + beta * (bX + bZ + mgB)
def pick2(np_, Nx, Nz, r0=14, c=2.5e-7, Ny=76):
    out = []
    for px in range(1, np_ + 1):
        if np_ % px == 0 and Nx % px == 0 and Nz % (np_ // px) == 0:
            pz = np_ // px; sp = span(Nx, Nz, 3.0, 1.0, px, pz); n = Nx * Ny * Nz / np_
            comp = c * n * sp * (1 + r0 / (Nx / px)); h = halo(Nx, Ny, Nz, px, pz)
            out.append((comp + h, f"{px}x1x{pz}", round(1e3 * comp, 2), round(1e3 * h, 2)))
    return sorted(out)
print("--- with halo (ms: total, grid, compute, halo)")
for (Nx, Nz, np_) in ((60, 90, 4), (120, 180, 4), (60, 90, 2), (240, 360, 4), (240, 360, 2), (60, 90, 5), (120, 180, 2)):
    print(Nx, Nz, np_, [(g, round(1e3 * t, 2), cm, h) for t, g, cm, h in pick2(np_, Nx, Nz)], " noRow:", pick2(np_, Nx, Nz, r0=0)[0][1])

def pick3(np_, Nx, Nz, f=0.37, r0=6, c=2.5e-7, Ny=76, beta=48/12.5e9):
    out = []
    for px in range(1, np_ + 1):
        if np_ % px == 0 and Nx % px == 0 and Nz % (np_ // px) == 0:
            pz = np_ // px; sp = span(Nx, Nz, 3.0, 1.0, px, pz); n = Nx * Ny * Nz / np_
            comp = c * n * ((1 - f) + f * sp) * (1 + r0 / (Nx / px))
            h = halo(Nx, Ny, Nz, px, pz, beta=beta)
            out.append((comp + h, f"{px}x1x{pz}", round(1e3 * comp, 2), round(1e3 * h, 2), round(sp, 3)))
    return sorted(out)
print("--- pick3 (f 0.37, r0 6), target halo | lab-ish halo (beta/20)")
for (Nx, Nz, np_) in ((60, 90, 4), (120, 180, 4), (240, 360, 4), (60, 90, 2), (120, 180, 2), (240, 360, 2), (60, 90, 5), (60, 90, 8), (40, 30, 2)):
    a = pick3(np_, Nx, Nz); b = pick3(np_, Nx, Nz, beta=48/12.5e9/20)
    print(Nx, Nz, np_, [(g, round(1e3 * t, 2), cm, h, s) for t, g, cm, h, s in a[:3]], "| lab:", b[0][1], "margin %.1f%%" % (100 * (a[1][0] / a[0][0] - 1) if len(a) > 1 else 0))
print("--- test expectations: target | node (beta/20) | node noRow")
for (Nx, Nz, np_) in ((60, 90, 4), (60, 90, 2), (120, 180, 2), (240, 360, 2), (60, 90, 5), (40, 30, 2)):
    a = pick3(np_, Nx, Nz); b = pick3(np_, Nx, Nz, beta=48/12.5e9/20); c = pick3(np_, Nx, Nz, beta=48/12.5e9/20, r0=0)
    mg = lambda L: "%s %.1f%%" % (L[0][1], 100 * (L[1][0] / L[0][0] - 1)) if len(L) > 1 else L[0][1]
    print(Nx, Nz, np_, "|", mg(a), "|", mg(b), "|", mg(c))
