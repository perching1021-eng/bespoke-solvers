# Validation protocol

Two separate questions, kept separate on purpose:
- **Verification:** does the code solve the equations we *think* it solves? (§6, unit and convergence tests)
- **Validation:** do the turbulence statistics come out right? (§1–5, compared with DNS)

## 1. Reference data
Moser, Kim & Mansour (1999), *Phys. Fluids* 11, 943: DNS of channel flow at $\mathrm{Re}_\tau = 395$.
Profiles in wall units as a function of $y/\delta$ and $y^+$. They are fetched by
`cases/channel395/reference/fetch_mkm.sh` from the AGARD database at torroja.dmt.upm.es
(provenance in `cases/channel395/reference/README.md`, task T-003).

## 2. Quantities compared
| Symbol | Meaning |
|---|---|
| $U^+(y^+)$ | mean streamwise velocity |
| $u'^+_\text{rms}, v'^+_\text{rms}, w'^+_\text{rms}$ | rms of resolved fluctuations, $\sqrt{\langle u'u'\rangle}/u_\tau$, etc. |
| $-\langle u'v'\rangle^+$ | resolved Reynolds shear stress |
| $\mathrm{Re}_\tau$ achieved | from wall shear stress; with constant bulk velocity forcing, this is an *output* |

Averages $\langle\cdot\rangle$ are over $x$, $z$ and time (after the transient), and over both channel halves using symmetry:
$U$, $\langle u'u'\rangle$, $\langle v'v'\rangle$, $\langle w'w'\rangle$ are symmetric about $y=\delta$, and $\langle u'v'\rangle$ is antisymmetric.

**The LES caveat.** LES rms values contain only resolved fluctuations, and a coarse LES will not
match DNS exactly. That is why the bar is "at least as good as OpenFOAM's LES on this case"
(ADR-0003), not "equal to DNS". If we compare total stresses (resolved plus modelled), we say
so explicitly.

## 3. Profile CSV contract
Every solver (OpenFOAM via `to_profile.py`, ours natively) writes the same file, so a single
script compares everything:
```
# case: channel395
# solver: ch395 a1b2c3d            (free text)
# nu: 2e-05                        (kinematic viscosity, simulation units)
# delta: 1.0                       (half-height)
# u_tau: 0.0079                    (optional; if absent, compare.py estimates it from dU/dy at the wall)
# averaging: t0=..., t1=..., samples=...
y_over_delta,U,uu,vv,ww,uv
0.0012,0.0071,....
```
`y_over_delta` lies in $[0, 1]$ (already folded). `U` is in simulation units. `uu, vv, ww, uv` are
$\langle u'u'\rangle$ etc. in simulation units (not rms), centred per $y$ row before folding; `uv` keeps the lower wall's sign (negative, as in the DNS files).
Extra columns (e.g. `nut`) and extra `# key: value` lines are allowed; `compare.py` ignores them.

**`u_tau`: give it, from the time-averaged driving force.** With the bulk velocity held fixed, the force per unit mass $\bar f$
(OpenFOAM: the mean pressure-gradient source; ours: the flow-rate correction) balances the wall shear over the averaging window, so
$u_\tau = \sqrt{\bar f\,\delta}$. In a statistically steady state this equals the total mean wall shear stress, i.e. $\nu\, \partial \langle U\rangle/\partial y|_w$
plus any SGS viscosity the discretisation leaves at the wall face. Taking it from the force therefore measures the *total* wall stress and
does not depend on a post-processing stencil. **Both codes must use the same definition**, since every
wall-unit error depends on it. The wall-gradient value may be given as `# u_tau_wall:` for reference.

**Half windows (ADR-0007).** A solver also writes the two halves of its averaging window in the same format (ours: `profile_h1.csv`,
`profile_h2.csv` next to `profile.csv`), each with its own `# averaging:` line, for `compare.py --halves LABEL h1.csv h2.csv`.

## 4. Error metrics (`cases/channel395/validate/compare.py`)
For each quantity $q$, interpolate the simulation profile (in $y/\delta$) onto the DNS points with
$y/\delta$ inside the simulated range, then compute the relative $L_2$ error

$$
\varepsilon_q = \sqrt{\frac{\sum_i \left(q^\text{sim}_i - q^\text{DNS}_i\right)^2 w_i}{\sum_i \left(q^\text{DNS}_i\right)^2 w_i}},
$$

with trapezoidal weights $w_i$ in $y/\delta$. Also reported: the peak value and its location
for $u'^+_\text{rms}$ (DNS peak near $y^+ \approx 15$), and $|\mathrm{Re}_\tau - 395|/395$.
Output is `errors.json` (machine-readable) plus a table, and plots if matplotlib is installed.

## 5. Acceptance (ADR-0003 **Proposed**, ADR-0007 Accepted; thresholds live in `bench/eval/spec.json`)
For each $q$ in $\{U^+, u'^+_\text{rms}, v'^+_\text{rms}, w'^+_\text{rms}, -\langle u'v'\rangle^+\}$:
$\varepsilon_q^\text{bespoke} \le \varepsilon_q^\text{OpenFOAM} + 0.01$, and the achieved
$\mathrm{Re}_\tau$ is within the same distance of 395 as OpenFOAM's, plus 1%. T-004 replaces
these placeholders with numbers once the baseline error table exists.

Under ADR-0007 the test is $\varepsilon_q + k\sigma_q \le \text{bar}_q$ ($k=2$), with $\sigma_q$ from the half-window
split (`compare.py --halves LABEL h1.csv h2.csv`; since A-062 each half is put in its own wall units, so $u_\tau$'s sampling error is
part of $\sigma_q$, as it is part of $\varepsilon_q$). The same absolute bar must hold on the hold-out cases
($\mathrm{Re}_\tau = 590$ required, 180 optional) with nothing retuned, and (A-062) so must the $\mathrm{Re}_\tau$ bar, as a fraction
of the target, and the minimum averaging window; both are checked on the refined run of gate B.3b too. In B.3b(a) an error that
grew under refinement counts as "not significantly worse" only if the pair resolves the accuracy slack ($k\sigma_\text{comb} \le$
slack); otherwise the gate is INCOMPLETE, so more noise can never turn a FAIL into a PASS. The half split has one degree of freedom:
$\hat\sigma/\sigma$ is half-normal, so $k = 2$ covers about 85 % one-sided, not 97.7 % (A-062 B2; batch means are the proposed fix). Their grids and flow rates come from the fixed resolution
policy in `cases/channel395/grid_policy.py` (O-001; `cases/channel395/README.md`, hold-out section). The solver should therefore also
write the two half-window profiles.

**Statistical convergence:** split the averaging window into two halves. The difference
between the half-window profiles is the statistical uncertainty, and it must be well below
the errors being compared. State the averaging window in eddy-turnover times
$t\,u_\tau/\delta$.

## 6. Verification ladder (our solver, in `ctest`)
1. Operators: discrete derivatives of analytic functions converge at the design order.
2. Poisson solver: manufactured solution, expected order, residual at round-off.
3. Steady laminar Poiseuille flow: exact solution to round-off (for second-order FD on any grid, the parabola is exact).
4. Periodic decaying vortex (Taylor–Green-like) in a box: decay rate vs the analytic one; temporal order of accuracy.
5. Divergence after projection at round-off, $\max|\nabla\cdot u| \lesssim 10^{-12}$ (relative).
6. Conservation: the bulk flow rate holds the target with constant-flow-rate forcing; kinetic energy budget sanity.
7. Restart: bitwise identical continuation (same rank count).
8. Parallel consistency: the same result (to round-off, or bitwise where designed) on 1, 2 and 4 ranks.
