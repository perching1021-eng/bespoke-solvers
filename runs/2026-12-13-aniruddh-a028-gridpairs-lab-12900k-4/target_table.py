import io, contextlib, runpy, math, time
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path("/tmp/claude-1001/s/905782694083/scratchpad/span.py")
span, halo = g["span"], g["halo"]
CASES = [("strong", 7680, 11520, p) for p in (900, 2700, 10800, 21600, 86400, 345600, 1382400)] + [
    ("weak", 3840, 5760, 1024), ("weak", 6480, 9720, 2916), ("weak", 11520, 17280, 8100), ("weak", 23040, 34560, 24300),
    ("weak", 37500, 56250, 78125), ("weak", 75000, 112500, 390625), ("weak", 135000, 202500, 1171875)]
def choose(np_, Nx, Nz, f=0.37, r0=6, c=2.5e-7, Ny=76, beta=48/12.5e9):
    out = []
    for px in range(1, np_ + 1):
        if np_ % px or Nx % px or Nz % (np_ // px): continue
        pz = np_ // px; sp = span(Nx, Nz, 3.0, 1.0, px, pz)
        if sp <= 0: continue
        n = Nx * Ny * Nz / np_; nx = Nx / px
        comp = c * n * ((1 - f) + f * sp) * (1 + r0 / nx); h = halo(Nx, Ny, Nz, px, pz, beta=beta)
        out.append((comp + h, px, pz, sp, comp, h))
    out.sort()
    return out
for kind, Nx, Nz, p in CASES:
    t0 = time.time(); o = choose(p, Nx, Nz)
    t, px, pz, sp, comp, h = o[0]; nx, nz = Nx // px, Nz // pz
    best_span = min(x[3] for x in o)
    sq = math.sqrt(Nx * Nz / p)
    print(f"{kind:6} p {p:8d} {Nx}x76x{Nz}: pick {px}x1x{pz} block {nx}x76x{nz} span {sp:.3f} (best {best_span:.3f}) nx/sqrt(nxz) {nx/sq:.2f} "
          f"comp {1e3*comp:.2f} halo {1e3*h:.2f} ms; {len(o)} grids; next {o[1][1]}x1x{o[1][2]} +{100*(o[1][0]/t-1):.1f}% ({time.time()-t0:.1f}s)")
