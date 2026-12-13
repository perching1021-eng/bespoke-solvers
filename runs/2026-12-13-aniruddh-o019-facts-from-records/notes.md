# O-019 step 1 (+ H1 snapshots, H2): facts table from existing records, no new runs

**Question (O-019):** why does ours need ~6.8× pimpleFoam's cells to pass the gates? Step 1 is a facts table from existing run records.
Everything here is analysis of records already registered; scripts and outputs are in this folder. Not a gate result.

**Method.** `facts.py` applies `compare.py`'s own functions (`load_profile`, `wall_units`, `errors`, `half_spread`) to each record's
`profile.csv` and halves: ε and σ per quantity with the run's own $u_\tau$ (as the gate does), and again with $u_\tau$ fixed to the DNS value
($\mathrm{Re}_\tau$ 392.24), plus the mean signed error of $u'^+$ and $w'^+$ in $y^+$ bands. Output `facts.json`.

## 1. ε (σ) with each run's own $u_\tau$ (the gate's normalisation)

| run (record) | Re_τ | U+ | u'+ | v'+ | w'+ | uv+ |
|---|---|---|---|---|---|---|
| OF 40x50x30 (`o007-of-consistent`) = the bar − 0.01 | 345.1 | 0.1050 (0.0016) | 0.1788 (0.0094) | 0.1861 (0.0175) | 0.1347 (0.0161) | 0.0723 (0.0111) |
| OF 40x50x60 (`a011-of-40x50x60`) | 377.7 | 0.0158 | 0.0654 | 0.1008 | 0.0835 | 0.0316 |
| OF 60x76x45 (`a011-of-60x76x45`) | 364.1 | 0.0462 | 0.0835 | 0.1203 | 0.1089 | 0.0377 |
| OF 60x76x90 (`a011-of-60x76x90`) | 384.8 | 0.0142 | 0.0626 | 0.0643 | 0.0716 | 0.0178 |
| OF no SGS 40x50x30 (`o007-of-nosgs`) | 353.5 | 0.0785 | 0.1674 | 0.1618 | 0.1381 | 0.0621 |
| ours 40x50x30 (`t017-stock-cfl10`) | 389.9 | 0.0253 (0.0029) | 0.0820 (0.0057) | 0.1520 (0.0055) | **0.2022** (0.0065) | 0.0255 (0.0051) |
| ours no SGS 40x50x30 (`o007-ours-nosgs`) | 398.3 | 0.0463 | 0.0520 | 0.1309 | 0.1912 (0.0053) | 0.0233 |
| ours 40x50x60 (`t017-z2-w24`, v1 base) | 402.7 | 0.0580 | 0.0650 (0.0044) | 0.0683 | 0.0706 | 0.0201 |
| ours 80x50x60 (`a008-x2z2-dt017`) | 388.0 | 0.0208 | 0.0178 (0.0136) | 0.0781 | 0.0724 | 0.0212 |
| ours 60x76x90 (`o009-ours-60x76x90-v1`) | 399.7 | 0.0498 | 0.0905 (0.0094) | 0.0427 | 0.0578 | 0.0150 |
| ours 60x76x90 (`a025-v4-acc-60x76x90-lab-12900k-2`) | 399.0 | 0.0479 | 0.0842 (0.0064) | 0.0436 | 0.0587 | 0.0151 |
| ours 90x114x135 (`a025-v4-ref2-90x114x135-lab-12900k-2`) | 387.4 | 0.0182 | 0.0731 (0.0030) | 0.0293 | 0.0482 | 0.0112 |

Which gate binds: at 40x50x30 ours fails only $w'^+$ (0.202 + 2σ vs bar 0.1447). At 40x50x60 ours passes the bar but fails B.3b(a) on
$u'^+$ against 60x76x90 (+0.0255 vs 0.0208, scorecard v1). 60x76x90 → 90x114x135 improves every quantity (v4 gates).

## 2. The same with $u_\tau$ fixed to the DNS value (fluctuations against the bulk-driven scale)

| run | U+ | u'+ | v'+ | w'+ | uv+ |
|---|---|---|---|---|---|
| OF 40x50x30 | 0.0337 | 0.1059 | 0.2782 | **0.2383** | 0.2515 |
| ours 40x50x30 | 0.0310 | 0.0832 | 0.1568 | **0.2068** | 0.0355 |
| OF 40x50x60 | 0.0338 | 0.0621 | 0.1304 | 0.1162 | 0.0639 |
| ours 40x50x60 | 0.0336 | 0.0493 | 0.0506 | 0.0499 | 0.0509 |
| OF 60x76x90 | 0.0317 | 0.0776 | 0.0789 | 0.0881 | 0.0290 |
| ours 60x76x90 (v4) | 0.0316 | 0.0695 | 0.0380 | 0.0457 | 0.0340 |

**Finding 1.** pimpleFoam's $\mathrm{Re}_\tau$ is 12.6 % low at 40x50x30, so dividing by its own $u_\tau$ inflates every fluctuation in wall
units by $1/0.874 = 1.144$. Its fluctuations are physically too weak (with the DNS $u_\tau$ its $w'^+$ error is 0.238), and the low $u_\tau$
cancels part of that: 0.238 → 0.135 in the gate's normalisation. Ours has $\mathrm{Re}_\tau$ within 1 %, so no such cancellation: 0.207 →
0.202. With the DNS $u_\tau$, ours on pimpleFoam's own mesh is closer to the DNS than pimpleFoam on all five quantities. The $w'^+$ gap at
40x50x30 is therefore not "OpenFOAM is accurate on a coarse mesh"; it is two errors of pimpleFoam (friction and fluctuation amplitude)
partly cancelling in wall units. The gate (own $u_\tau$, the standard practice, ADR-0003) stays as it is (decision A); this is a fact for
the report, not a proposal to change the gate.

## 3. Where the $u'^+$ error sits (mean signed error, own $u_\tau$, by $y^+$ band [0,5) [5,30) [30,100) [100,∞))

| run | u'+ bands | w'+ bands | u'+ peak (y+) |
|---|---|---|---|
| OF 40x50x30 | −0.098, +0.522, +0.464, +0.037 | −0.138, −0.150, −0.160, −0.123 | 3.43 (17.9) |
| OF 60x76x90 | −0.074, −0.036, −0.038, −0.104 | −0.036, −0.061, −0.073, −0.067 | 2.72 (15.6) |
| ours 40x50x30 | +0.264, +0.294, −0.000, −0.104 | −0.204, −0.307, −0.288, −0.153 | 3.10 (10.2) |
| ours 40x50x60 | +0.150, +0.038, −0.069, −0.102 | −0.071, −0.103, −0.084, −0.054 | 2.77 (10.5) |
| ours 80x50x60 | +0.098, +0.060, +0.021, −0.012 | −0.120, −0.160, −0.111, −0.032 | 2.79 (14.9) |
| ours 60x76x90 (v4) | +0.043, −0.108, −0.136, −0.122 | −0.037, −0.061, −0.059, −0.049 | 2.63 (12.8) |
| ours 90x114x135 (v4) | −0.039, −0.136, −0.135, −0.098 | −0.036, −0.054, −0.036, −0.041 | 2.60 (14.3) |
| DNS peak | | | 2.74 (14.2) |

**Finding 2.** On refined meshes both codes converge to $u'^+$ about 0.10–0.13 *below* the DNS for $y^+ > 30$ (ours 60x76x90 and
90x114x135; pimpleFoam 60x76x90: −0.104 for $y^+ \ge 100$). The ε weights are uniform in $y/\delta$, so this outer band carries 70–80 % of
$\varepsilon^2$ (`o009-ours-60x76x90-v1/urms_split.txt`). At 40x50x60 ours has a near-wall overshoot (peak at $y^+$ 10.5, too close to the
wall: $\Delta x^+ \approx 40$) that partly offsets the outer deficit, so its ε is lower than the refined mesh's. That is the B.3b(a)
"refinement makes $u'^+$ worse" failure: the coarse mesh is closer to MKM by error cancellation. A common cause of the outer deficit in
both codes is the tutorial's box, $4\delta \times 2\delta$ in $x \times z$ against MKM's $2\pi\delta \times \pi\delta$ (hypothesis H4, test
pre-registered in O-019: same spacing in a $6.4 \times 2 \times 3.2$ box).

## 4. H1 (our statistic filters the variance): single-snapshot estimate

`h1_filter.py` reads a `restart.bin` and compares, per row, the variance of the centre-averaged $u_c = (u_i + u_{i+1})/2$ (what `Stats`
samples) with the variance of the face values themselves: ratio $r_u$, and $r_w$ for $w$ in $z$. `h1_eps.py` then divides the profiles'
$uu$, $ww$ by those ratios.

| mesh (snapshot / profile) | $r_w$ wall → centre | $r_u$ | ε $w'^+$ as written → face | ε $u'^+$ as written → face |
|---|---|---|---|---|
| 40x50x30 (`t017-stock-cfl10`) | 0.49 → 0.96 | 0.93–0.97 | 0.2022 → 0.1426 (σ 0.0070) | 0.0820 → 0.0862 |
| 40x50x60 (`t017-z2-cfl10`) | 0.81 → 0.99 | 0.93–0.96 | 0.0718 → 0.0579 | 0.0655 → 0.0501 |
| 60x76x90 (`a025-v4-acc`) | 0.89 → 0.99 | 0.94–0.97 | 0.0587 → 0.0523 | 0.0842 → 0.0664 |

**Finding 3 (estimate).** The centre average removes up to half of $\langle w'w'\rangle$ in the first rows at 40x50x30 ($\Delta z^+ = 26$).
With face variances ours' $w'^+$ error at 40x50x30 would drop from 0.202 to about 0.143, still above the bar once σ is added (0.157 vs
0.1447). Caveat: one snapshot per mesh. The proper test (face accumulators in `Stats`, branch `aniruddh/O-019-face-variance`) is
pre-registered in O-019 and running on lab-2.

## 5. H2 (SGS setup): no difference found

The tutorial (`cases/channel395/openfoam/spec/constant/turbulenceProperties`) uses WALE with `delta cubeRootVol`, `deltaCoeff 1`, and the
default coefficients $C_k = 0.094$, $C_w = 0.325$ (`kb/solvers/openfoam.md`). Ours (`Channel::updateNut`) implements OpenFOAM's WALE form
with $\Delta = (\Delta x\,\Delta y\,\Delta z)^{1/3}$, $C_k = 0.094$, $C_w = 0.325$. Same model, same filter width, same constants. Remaining
differences are discretisation (staggered vs collocated gradients) and $\nu_t = 0$ at the wall vs zero-gradient (README). The no-SGS
records show the SGS model is not what makes ours' $w'^+$ low: without it, ours' $w'^+$ error is 0.191 against 0.202 with it.
