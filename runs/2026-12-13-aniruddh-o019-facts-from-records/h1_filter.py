"""O-019 H1: how much does averaging face velocities to cell centres (as Stats::sample does) reduce the variance?
From one restart.bin (u, v, w, p; x fastest, then y, then z; no ghosts): per y row j,
  r_u = var(0.5 (u_i + u_{i+1})) / var(u_i)        (u on x-faces, at the cell-centre y: same y, filtered in x)
  r_w = var(0.5 (w_k + w_{k+1})) / var(w_k)        (w on z-faces, filtered in z)
  r_v = var(0.5 (v_j + v_{j+1})) / (0.5 (var v_j + var v_{j+1}))   (v on y-faces; average of the face variances as the unfiltered one)
Folded onto the lower half like the profile CSV (rows j and Ny-1-j).
usage: h1_filter.py restart.bin Nx Ny Nz [out.json]"""
import array, json, sys

path, Nx, Ny, Nz = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
a = array.array("d")
a.frombytes(open(path, "rb").read())
n = Nx * Ny * Nz
assert len(a) == 4 * n, (len(a), n)
U, V, W = a[0:n], a[n:2 * n], a[2 * n:3 * n]
idx = lambda i, j, k: i + Nx * (j + Ny * k)


def var(xs):
    m = sum(xs) / len(xs)
    return sum((x - m) ** 2 for x in xs) / len(xs)


ru, rw, rv, vu, vw = [], [], [], [], []
for j in range(Ny):
    uf = [U[idx(i, j, k)] for k in range(Nz) for i in range(Nx)]
    uc = [0.5 * (U[idx(i, j, k)] + U[idx((i + 1) % Nx, j, k)]) for k in range(Nz) for i in range(Nx)]
    wf = [W[idx(i, j, k)] for k in range(Nz) for i in range(Nx)]
    wc = [0.5 * (W[idx(i, j, k)] + W[idx(i, j, (k + 1) % Nz)]) for k in range(Nz) for i in range(Nx)]
    vf0 = [V[idx(i, j, k)] for k in range(Nz) for i in range(Nx)]
    vf1 = [V[idx(i, j + 1, k)] if j + 1 < Ny else 0.0 for k in range(Nz) for i in range(Nx)]
    vc = [0.5 * (x + y) for x, y in zip(vf0, vf1)]
    vu.append(var(uf)); vw.append(var(wf))
    ru.append(var(uc) / var(uf)); rw.append(var(wc) / var(wf))
    rv.append(var(vc) / (0.5 * (var(vf0) + var(vf1))))
half = (Ny + 1) // 2
fold = lambda r: [0.5 * (r[j] + r[Ny - 1 - j]) for j in range(half)]
out = {"r_u": fold(ru), "r_w": fold(rw), "r_v": fold(rv), "var_u_face": fold(vu), "var_w_face": fold(vw)}
for j in range(half):
    print(f"j {j:2d}  r_u {out['r_u'][j]:.4f}  r_w {out['r_w'][j]:.4f}  r_v {out['r_v'][j]:.4f}")
if len(sys.argv) > 5:
    json.dump(out, open(sys.argv[5], "w"), indent=1)
