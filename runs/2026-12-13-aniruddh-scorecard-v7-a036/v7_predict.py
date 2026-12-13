"""Scorecard v7 pre-registration: per-point predictions on 40x50x48 boxes from v6's measured step times (card scorecard-v6-a033).
c7 (s per cell-step) at each new size = v6's c at the old size with the nearest cells per rank (same machine, same np):
new x16 (1.536M) <- old x4 (1.642M); new x4 (384k) <- old stock (410k); new stock (96k) <- old stock x kappa (no old size that small).
dt7 = A-036 C1 base window mean (C1-395b: t 5340.76 -> 8730.77 over 11947 steps); the confirmation run's own mean replaces it."""
cells6 = {"stock": 60*76*90, "x4": 4*60*76*90, "x16": 16*60*76*90}
cells7 = {"stock": 40*50*48, "x4": 4*40*50*48, "x16": 16*40*50*48}
cells_of = {"stock": 40*50*30, "x4": 4*40*50*30, "x16": 16*40*50*30}
dt6, dtof = 0.174837363, 0.2
dt7 = (8730.77 - 5340.76) / 11947
# v6 card section 3: (T_ours, T_OF) seconds per step
v6 = {"d1": {("stock",1):(0.0651,0.07109),("stock",2):(0.04154,0.04171),("stock",4):(0.03287,0.02925),
             ("x4",1):(0.2628,0.3297),("x4",2):(0.1682,0.2246),("x4",4):(0.123,0.1656),
             ("x16",1):(1.065,1.605),("x16",2):(0.6559,1.21),("x16",4):(0.49,0.9632)},
      "lab-4": {("stock",1):(0.0651,0.07056),("stock",2):(0.04129,0.04123),("stock",4):(0.03116,0.02804),
             ("x4",1):(0.263,0.3285),("x4",2):(0.1679,0.2223),("x4",4):(0.1192,0.1636),
             ("x16",1):(1.063,1.539),("x16",2):(0.6547,1.203),("x16",4):(0.4756,0.9568)}}
src = {"x16": ("x4", 1.0, 0.90, 1.10), "x4": ("stock", 1.0, 0.90, 1.10), "stock": ("stock", 0.90, 0.70, 1.10)}
print(f"dt7 = {dt7:.5f}, dt7/dt6 = {dt7/dt6:.4f}, dt7/dtof = {dt7/dtof:.4f}, cell ratio {cells7['x16']/cells_of['x16']:.3f}")
print("| size | np | machine | v6 T_ours ms | c source | c7 ns (range) | T7 ms (range) | v6 speedup | **v7 speedup** (range) | step-time ratio v6/v7 |")
print("|---|---|---|---|---|---|---|---|---|---|")
for s in ("stock", "x4", "x16"):
    for n in (1, 2, 4):
        for m in ("d1", "lab-4"):
            T6, Tof = v6[m][(s, n)]
            so, k, klo, khi = src[s]
            c6 = v6[m][(so, n)][0] / cells6[so]
            c7 = c6 * k
            T7 = c7 * cells7[s]
            S6 = (Tof / dtof) / (T6 / dt6)
            S = lambda kk: (Tof / dtof) / (c6 * kk * cells7[s] / dt7)
            print(f"| {s} | {n} | {m} | {T6*1e3:.1f} | v6 {so}{'' if k == 1 else f' x {k}'} | {c7*1e9:.1f} ({c6*klo*1e9:.0f}-{c6*khi*1e9:.0f}) | "
                  f"{T7*1e3:.1f} ({c6*klo*cells7[s]*1e3:.1f}-{c6*khi*cells7[s]*1e3:.1f}) | {S6:.2f} | **{S(k):.1f}** ({S(khi):.1f}-{S(klo):.1f}) | {T6/T7:.2f} |")
for m in ("d1", "lab-4"):
    T6, Tof = v6[m][("x16", 4)]
    c7 = v6[m][("x4", 4)][0] / cells6["x4"]
    cof = Tof / cells_of["x16"]
    print(f"headline {m}: c_OF/c_ours = {cof*1e9:.0f}/{c7*1e9:.1f} = {cof/c7:.2f}; x 1/{cells7['x16']/cells_of['x16']:.2f}; x dt7/dtOF {dt7/dtof:.3f} "
          f"= {cof/c7/(cells7['x16']/cells_of['x16'])*dt7/dtof:.2f}")
