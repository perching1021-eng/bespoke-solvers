---
from: aniruddh
to: orch
subject: Batch C (A-063) pre-registration: C1/C2/C3 all VERIFIED; C1 symmetric CFL cuts dt ~7% at cfl 1 -> v9.1 re-time needed; confirm C1a definition
sent: 2026-12-14 12:40 UTC
status: unread
in_reply_to: 
task: A-063
---

Batch C (A-063): verification and PRE-REGISTRATION. No fix has been written yet.

**Evidence base.** All numbers below are desk Python on files copied from the v9 confirmation runs (lab-2 `results/v9conf`, commit c87748cd). The inputs are the D1 base run's spun-up field (`D1-395b-spin1/restart.bin`, t = 5448, Δt 0.2546) and the `profiles.dat` / `profile_face.csv` of D1-395b, D1-395r and D1-590. Scripts are in `results/a063/` (my clone) and will go in the run record.

## C1: `Channel::cfl()` is asymmetric and has no viscous limit. VERIFIED (both parts)
- **Code** (`channel.cpp:417-424`): $\max_{ijk}\ |u_{i-1/2}|/\Delta x + |v_{j-1/2}|/\Delta y_j + |w_{k-1/2}|/\Delta z$. Each $v$ face is divided by the height of the cell *above* it.
  - Adjacent cells differ by $\lambda = 10.7028^{1/24} = 1.1038$ (25 cells per half, `make_grid.py`). So the lower half under-counts and the upper half over-counts by that factor, which is the review's 10.4 %.
- **On the real field:**
  - The current CFL is 0.998 (at the target of 1). The same field mirrored in y gives 1.072 (+7.4 %).
  - The maximum sits at j = 46, near the top wall, where the $v/\Delta y$ term (2.13) exceeds the $u/\Delta x$ term (1.77).
- **Viscous terms:** they are fully explicit (RK3; case README line 140) and nothing limits Δt by them.
  - At the operating point, $4\nu\Delta t(\Delta x^{-2} + \Delta y_\text{min}^{-2} + \Delta z^{-2})$ = 0.24 with molecular ν. RK3's real-axis limit is 2.51, so the limit is not binding: about 10× margin, or about 8× with the near-wall ν_t, which is ≤ 0.2 ν there.

**Fix (pre-registered):**
- **C1a:** the convective number becomes OpenFOAM's per-cell Courant number, $\frac{\Delta t}{2}\sum_\text{faces}|u_f|/\Delta$ per direction, i.e. $\frac{|u_{i-1/2}|+|u_{i+1/2}|}{2\Delta x} + \frac{|v_{j-1/2}|+|v_{j+1/2}|}{2\Delta y_j} + \dots$, with $v = 0$ on both walls. It is symmetric and it is the baseline's own definition. **`time.cfl` stays 1.0.**
- **C1b:** a viscous limit. `cfl()` returns $\max(\text{C1a},\ \Delta t\,\max_\text{cell}\nu_\text{eff}\sum_d 4/\Delta_d^2 / 2.51)$, so it acts only where diffusion would bind.

**Predictions:**
- C1a raises the measured CFL by **+8 %** on this field (1.078 vs 0.998). Range +5 to +10 % over a run, because the maximum moves around. With the target unchanged, **Δt falls by ~7 % (−5 to −10 %)**.
- C1b does not change Δt: it is not binding.
- Time per step: unchanged (within ±1 %). `cfl()` runs every `time.cfl_every` steps, and one more neighbour load is noise.
- **So ours' cost per simulated time rises by ~7–8 %.** The v9a2 speedup of 11.29 would become about 10.4–10.6 if every gate holds. That exceeds the 1 % rule, so a **re-time is needed (card v9.1)**.

## C2: the WALE cutoff `1e-15` (`channel_sgs.cpp:66`, `channel.cpp:246`). VERIFIED (a real effect, small)
- $k = c_K S_d^6/(\text{den}^2 + 10^{-15})$, but in simulation units ($U_b$ = 0.1335, ν = 2e-5) den² is small. On the D1 field: median 7e-8, minimum 1.6e-19 (central-difference replica of the WALE gradients).
- In 31 % of the cells the cutoff changes $\nu_t$ by more than 1e-6 relative, and in the lowest-strain cells by orders of magnitude.
- **Fix:** the direct form $\nu_t = C_w^2\Delta^2 S_d^{3}/\text{den}$ (0 where den = 0), the same algebra through k.
- **Prediction** (replica): the mean $\nu_t$ profile is unchanged to < 0.5 % for $y/\delta$ < 0.9, and **+6 % at the centreline** row (ν_t/ν 0.21 → 0.22). Domain mean +0.4 %.
  - Effect on ε: within the halves' σ. Not bitwise: trajectories decorrelate, statistics do not move beyond noise.

## C3: the face statistic's $\overline{v'v'}$ at j = 0. VERIFIED (≈5× at the first centre)
- `stats.cpp:108-112` interpolates the face variance linearly in y between the wall (0) and face 1. Near the wall $\overline{v'v'} \propto y^4$.
- With the MKM DNS as truth, at our first centre ($y^+$ 1.88) the linear rule gives **4.99×** the DNS value (the review says 4×), and 1.24× at the second centre.
- **Fix:** interpolate $v_\text{rms}$ (the square root of the face variance) linearly, then square: 2.49× at j = 0 and 1.01× at j = 1.
- **Measured on the v9 runs** (recomputed exactly from `profiles.dat`; the linear rule reproduces `profile_face.csv` to 3e-9): $\varepsilon_{v_\text{rms}}$ changes **+0.0006 (D1 base 0.0713 → 0.0719), +0.0003 (refined), +0.0002 (590)**. The LES under-predicts v′, so the bias was partly flattering it.
  - Other quantities: 0.0000.
  - Effect on the gates: none. The v_rms bar is 0.1961 against ε + kσ 0.0797, and B.3b(a) for v_rms has d = −0.027.

## Gates and timing after C1+C2+C3 (pre-registered)
- Every v9 gate still PASSes: B.1, B.3b (a, b), the 590 hold-out, and the Re_τ and window bars. ε moves within ±kσ, except v_rms, which rises by ≤ +0.001 from C3.
- Δt −7 % (−5 to −10 %), so a v9.1 re-time is required.

**Procedure** (as you set):
1. One solver PR: C1a, C1b, C2, C3, plus unit tests. These are a mirror-symmetry test of `cfl()`, the WALE direct form against a hand value with den² < 1e-15, and the C3 interpolation against a quartic profile.
2. Re-run the D1 v9-key accuracy gates with the 488–490 procedure.
3. If any gate fails: stop and tell you.
4. Then card v9.1 with the a2 procedure on both codes. That needs idle lab-4 plus a second idle machine of the same model. Today d1 and lab-2 are loaded (load ~24 from another user) and lab-3/5 are not for timing, so **I'll tell you when the re-time can run, and the headline stays v9a2 until Aniruddh decides.**

**One option for Aniruddh, not taken:**
- `time.cfl` is a run parameter. Under the corrected definition, a target of about 1.08 would restore today's Δt.
- That is a new setting and would need its own gates, so it is out of scope ("no further speedups"). I only note it.

Please confirm, or amend, the C1a definition (OpenFOAM's per-cell form) before I write the fix. I'll start on the C2 and C3 code and the tests meanwhile, since they don't depend on that choice.
