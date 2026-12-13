# Why our solver needs more cells than pimpleFoam for the same gates (O-019)

_O-019, 2026-12-13, aniruddh's agent; revision 4. Steps 1–3 are done, and the proposal (step 4, task A-036) has run: **C1 (40×50×48)
passes every gate with the face statistic on two independent realisations**: the selection run (`a036-cell-ratio-candidates-lab-12900k-2`)
and a pre-registered confirmation (`a036-c1-confirmation-noise029`). No speedup follows until the pre-registered scorecard v7. Every number cites a run record (`runs/<name>` on `coord`, without the `2026-12-1x-aniruddh-` prefix)._

## The question
Scorecard v5 (CLAIMABLE, 1.51× on d1) decomposes as

$$\text{speedup} \approx \underbrace{11.8}_{\text{pimpleFoam / ours, cost per cell per step}} \times \underbrace{\tfrac{1}{6.84}}_{\text{cell ratio}} \times \underbrace{\tfrac{0.175}{0.2}}_{\Delta t\ \text{ratio}} .$$

Our accuracy mesh is 60×76×90 (410k cells), against pimpleFoam's 40×50×30 (60k). Aniruddh asked why pimpleFoam is accurate enough on a much
coarser mesh while we are not. The cell ratio is now the largest factor left, so it is the main lever.

## Short answer
1. **It is not that pimpleFoam is accurate on a coarse mesh.** On its own mesh, pimpleFoam's $\mathrm{Re}_\tau$ is 12.6 % low (345 against
   392). The gate normalises by each code's own $u_\tau$, which inflates pimpleFoam's fluctuations in wall units by $1/0.874 = 1.144$ and hides
   part of their deficit. With the DNS $u_\tau$, ours on pimpleFoam's mesh is closer to the DNS than pimpleFoam on all five quantities
   (`o019-facts-from-records`, §2). In the gate's normalisation, ours fails only $w'^+$ on that mesh.
2. **Our statistic cost us part of $w'^+$.** We sampled $u$ and $w$ averaged to cell centres, a two-point filter that removes up to half of
   $\langle w'w'\rangle$ in the first rows at $\Delta z^+ = 26$. The variance of the face values themselves (the solver's own unknowns)
   lowers our $w'^+$ error on pimpleFoam's mesh from 0.199 to 0.140. That is not quite enough: with $2\sigma$ it is 0.150 against the bar
   0.145 (`o019-h1-h3-h4-lab-12900k-2`). With $v$ at its own faces too (#111), $v'^+$ falls from 0.156 to 0.135 and $w'^+$ is unchanged
   (`o019-vvf-identity-lab-12900k-2`).
3. **The refinement gate (B.3b) failed through error cancellation, not because our solver gets worse.** On refined meshes both codes
   converge to $u'^+$ about 0.1 below the DNS for $y^+ > 30$. On 40×50×60, our near-wall overshoot offsets that deficit, so the coarse mesh
   looks better than the refined one. This is not a box-size effect (tested), and more SGS dissipation does not help (tested).
4. **Result (A-036):** of two pre-registered coarser meshes, both judged with the face statistic (Aniruddh's decision), **40×50×48
   passes everything**: B.1, B.3b (a)+(b) against 60×76×72, and the 590 hold-out. Its cell ratio is **1.60** (60×76×90: 6.84). 40×50×40
   fails B.3b(a) on $U^+$, as predicted. C1's $u'^+$ refinement test passes by a margin of only 0.0004, so C1 is selected pending one
   independent confirmation run.
5. **In the gate's normalisation the refinement test is sensitive to $u_\tau$.** Our $\mathrm{Re}_\tau$ moves by 1–3 % between meshes,
   and the $U^+$ error moves with it far more than its $\sigma$. So B.3b(a) on $U^+$ can fail although the mean profile's shape does not
   get worse (exploratory 60×76×45 below).

## Facts (step 1; `o019-facts-from-records`)
ε is the relative $L_2$ error against MKM over $y/\delta$; σ is the half-window spread; the bar is pimpleFoam's ε + 0.01 (ADR-0007).

| mesh | code | $\mathrm{Re}_\tau$ | $U^+$ | $u'^+$ | $v'^+$ | $w'^+$ | $-\overline{u'v'}^+$ |
|---|---|---|---|---|---|---|---|
| 40×50×30 | pimpleFoam (bar − 0.01) | 345.1 | 0.1050 | 0.1788 | 0.1861 | 0.1347 | 0.0723 |
| 40×50×30 | ours (`t017-stock-cfl10`) | 389.9 | 0.0253 | 0.0820 | 0.1520 | **0.2022** | 0.0255 |
| 40×50×60 | ours (`t017-z2-w24`) | 402.7 | 0.0580 | 0.0650 | 0.0683 | 0.0706 | 0.0201 |
| 60×76×90 | ours (`a025-v4-acc-60x76x90-lab-12900k-2`) | 399.0 | 0.0479 | 0.0842 | 0.0436 | 0.0587 | 0.0151 |
| 60×76×90 | pimpleFoam (`a011-of-60x76x90`) | 384.8 | 0.0142 | 0.0626 | 0.0643 | 0.0716 | 0.0178 |
| 90×114×135 | ours (`a025-v4-ref2-90x114x135-lab-12900k-2`) | 387.4 | 0.0182 | 0.0731 | 0.0293 | 0.0482 | 0.0112 |

The same errors with $u_\tau$ fixed to the DNS value (`facts.json` in the record), 40×50×30: pimpleFoam $w'^+$ 0.238, $v'^+$ 0.278,
$-\overline{u'v'}^+$ 0.252; ours 0.207, 0.157, 0.036.

**The mean profile** (#112 follow-up i). On 60×76×90, our $U^+$ error (0.048) is larger than pimpleFoam's (0.014). The mean profile was
Prof. Konduri's own correctness check, so this matters even though $U^+$ is not the binding gate. In the DNS's $u_\tau$ the two are the
same (0.0316 against 0.0317; `o019-secondary-normalisation`). The difference comes from $u_\tau$: our $\mathrm{Re}_\tau$ is 399 (+1.7 %),
pimpleFoam's 384.8 (−1.9 %). In own units a 2 % error in $u_\tau$ scales $U^+$ by 2 % across the whole outer region, and that dominates
the $U^+$ error. pimpleFoam's low $u_\tau$ happens to bring its profile closer to the DNS in its own units (0.014, against 0.032 in the
DNS's $u_\tau$). The gap is not in the shape of our mean profile.

**Which gate binds.** 40×50×30: $w'^+$ (B.1). 40×50×60: passes B.1, fails B.3b(a) on $u'^+$ against 60×76×90 (+0.0255 against
$2\sigma_\text{comb}$ = 0.0208, scorecard v1; again +0.0216 against 0.0167 in `o019-h1-h3-h4-lab-12900k-2`). 60×76×90 → 90×114×135 improves
every quantity, so 60×76×90 is the coarsest mesh that has passed everything so far.

## Hypotheses and tests (step 2)
Each test was pre-registered in the O-019 task note before it ran.

| | hypothesis | test | verdict |
|---|---|---|---|
| H1 | our centre-averaged statistic filters $\langle u'u'\rangle$, $\langle v'v'\rangle$, $\langle w'w'\rangle$ | face-variance accumulators in `Stats` (PR #111, merged); rerun of 40×50×30, 40×50×60, and v4's acc gate run (bitwise the same trajectory) | **material, not sufficient alone:** $w'^+$ at 40×50×30 0.1986 → 0.1397 (ε + 2σ 0.150 against bar 0.145); $v'^+$ 0.156 → 0.135 (VVF); does not fix B.3b(a) |
| H2 | WALE set up differently | line-by-line comparison with the tutorial's `turbulenceProperties` | **no difference:** same model, $\Delta = V^{1/3}$, $C_k = 0.094$, $C_w = 0.325$ |
| H3 | pimpleFoam's extra numerical dissipation helps; would more help ours? | $C_w$ 0.2 and 0.5 at 40×50×30 (diagnostic) | **rejected for $w'^+$:** $C_w$ 0.5 worse by 0.021 (> $2\sigma_\text{comb}$ 0.015), although its $\mathrm{Re}_\tau$ drops to 376; no SGS at all gives 0.191 |
| H4 | the tutorial's $4\delta\times2\delta$ box truncates the outer scales ($u'^+$ deficit) | 40×50×60 spacing in a $6.4\times2\times3.2$ box (≈ MKM's $2\pi\times\pi$), from laminar, against the same in $4\times2\times2$ | **rejected:** outer $u'^+$ band −0.110 against −0.100; matches Lozano-Durán & Jiménez (2014) |

## The refinement failure (step 3)
Mean signed $u'^+$ error by $y^+$ band, own $u_\tau$:

| mesh | [0, 5) | [5, 30) | [30, 100) | [100, ∞) | peak (at $y^+$) |
|---|---|---|---|---|---|
| ours 40×50×60 | +0.150 | +0.038 | −0.069 | −0.102 | 2.77 (10.5) |
| ours 60×76×90 | +0.043 | −0.108 | −0.136 | −0.122 | 2.63 (12.8) |
| ours 90×114×135 | −0.039 | −0.136 | −0.135 | −0.098 | 2.60 (14.3) |
| pimpleFoam 60×76×90 | −0.074 | −0.036 | −0.038 | −0.104 | 2.72 (15.6) |
| DNS | | | | | 2.74 (14.2) |

- ε weights the channel uniformly in $y/\delta$, so the $y^+ > 100$ band carries 70–80 % of $\varepsilon^2$.
- At $\Delta x^+ \approx 40$ (nx 40) our near-wall peak sits too close to the wall and too high. That offsets the outer deficit in ε. On
  refinement the overshoot goes away first, so ε rises before it falls.
- Both codes share the outer deficit of about 0.1, and the box is not the cause. Its cause is still open.
- The ensemble σ would roughly double the B.3b(a) tolerance (known; ADR after the report). The v1 failure would then pass, but decision A
  keeps the gate as it is.

## Exploratory: 60×76×45 (post hoc, NOT CLAIMED; `o019-x45-exploratory-lab-12900k-2`)
The refinement partner of pimpleFoam's own mesh (1.5× in every direction). It is the optional run of Aniruddh's middle path, with no
gate attached. It was built before VVF, so its face statistic has $v$ centred. $\mathrm{Re}_\tau$ is 397.2.

| ε (σ), own $u_\tau$ | $U^+$ | $u'^+$ | $v'^+$ | $w'^+$ | $-\overline{u'v'}^+$ |
|---|---|---|---|---|---|
| bar | 0.1150 | 0.1888 | 0.1961 | 0.1447 | 0.0823 |
| 60×76×45, centre | 0.0430 | 0.0737 (0.0072) | 0.0952 | 0.1363 (0.0061) **B.1 fails** | 0.0227 |
| 60×76×45, face ($u$, $w$) | | 0.0663 (0.0071) | | 0.1006 (0.0062) | |
| B.3b(a) from 40×50×30 (R3), centre | **+0.0189 / 0.0029 FAIL** | +0.0013 / 0.0169 | −0.0611 | −0.0623 | +0.0015 |

- In the gate's normalisation the pair fails B.3b(a) on $U^+$, not on $u'^+$. The $U^+$ error goes from 0.024 to 0.043 because
  $\mathrm{Re}_\tau$ goes from 389 to 397.
- In the DNS's $u_\tau$ the $U^+$ error is unchanged (0.0317 → 0.0310), and the pair passes B.3b(a) on every quantity with either
  statistic.
- Our $\mathrm{Re}_\tau$ is not monotone in resolution. Refining z raises it (389 at 40×50×30, 402 at 40×50×60); refining x lowers it
  (387 at 90×114×135). The halves' σ of $U^+$ is about 0.001–0.002, and the $U^+$ error moves by about 0.0024 per unit of $\mathrm{Re}_\tau$. So in own units any pair whose
  $\mathrm{Re}_\tau$ rises by more than about 0.5 % on refinement fails B.3b(a) on $U^+$. This went into A-036's predictions before any of its runs.

## Result (step 4; task A-036; `a036-cell-ratio-candidates-lab-12900k-2`)
Pre-registered before any run (v2, approved by orch): two candidates, both judged with the **face statistic** ($u$, $v$, $w$ each at
its own faces). That statistic was adopted after O-019 found that the centre average filters the variance, and it was fixed before any
A-036 run. The centre statistic is reported side by side. The coarsest candidate that passes everything is selected.
- Each run starts from laminar and discards $t \ge 5000$ (590: 3000) exactly.
- The windows are 21.7–27.2 eddy turnovers.
- Lab-2, np 4, main 75d812b with the accuracy keys of v4–v6.

| candidate | statistic | B.1 | B.3b (a) + (b) | 590 hold-out | verdict |
|---|---|---|---|---|---|
| **C1** 40×50×48 → 60×76×72 | **face** | PASS ($w'^+$ ε + 2σ 0.091 / 0.145) | **PASS** ($u'^+$ +0.0162 / 0.0166; $U^+$ −0.0074) | PASS | **selected; confirmed on realisation 2 (below); cell ratio 1.60** |
| C1 | centre | PASS | FAIL ($u'^+$ +0.0217 / 0.0175) | PASS | — |
| C2 40×50×40 → 60×76×60 | face | PASS ($w'^+$ 0.113) | FAIL ($U^+$ +0.0057 / 0.0043; $\mathrm{Re}_\tau$ 397.0 → 399.7) | PASS | not selected |
| C2 | centre | FAIL ($w'^+$ 0.148) | FAIL ($U^+$) | PASS | — |

- **Against the predictions:**
  - C2's $U^+$ failure was predicted; C1 passing was put at about 0.6.
  - C1's $u'^+$ landed on the stated risk case (+0.017 if $u'^+$ falls with nz as fast as $w'^+$) and passed by 0.0004.
  - C1's $U^+$ passed because its base came out at $\mathrm{Re}_\tau$ 400.9 (not ~397) and fell on refinement.
- **The thin $u'^+$ margin:** the halves' σ underestimates the run-to-run spread (§ Facts, A-011), so another realisation could fall on
  either side. The runs are deterministic: re-running the same recipe reproduces them bit for bit and is not an independent test.
- **Confirmation (orch's decision, 13 Dec 08:49 UTC):** one independent realisation of C1, made by changing the initial-noise amplitude
  `run.noise` from 0.3 to 0.29 (no code change), for the base 40×50×48, the refined 60×76×72 and the 590 run, drawn once.
  - If it passes every gate (face statistic, own $u_\tau$), scorecard v7 times C1.
  - If it fails any gate, v6 stays the headline and C1 is reported as a near-miss.
  - Both realisations are reported side by side, whatever the second shows.
- **Confirmation result: PASS** (`a036-c1-confirmation-noise029`; d1, lab-2 and lab-4 in parallel; the same build and recipe). Every gate
  passes with the face statistic in own units, and also in the three other combinations. R1 = selection, R2 = confirmation:

  | q | bar | B.1 ε + 2σ, R1 / R2 | B.3b(a) change / tol, R1 / R2 | 590 ε + 2σ, R1 / R2 |
  |---|---|---|---|---|
  | $U^+$ | 0.1150 | 0.0587 / 0.0615 | −0.0074 / 0.0057 · −0.0070 / 0.0063 | 0.0687 / 0.0701 |
  | $u'^+$ | 0.1888 | 0.0711 / 0.1011 | +0.0162 / 0.0166 · +0.0128 / 0.0522 | 0.0993 / 0.1031 |
  | $v'^+$ | 0.1961 | 0.0849 / 0.0988 | −0.0359 / 0.0205 · −0.0233 / 0.0334 | 0.0532 / 0.0469 |
  | $w'^+$ | 0.1447 | 0.0914 / 0.1057 | −0.0134 / 0.0237 · −0.0135 / 0.0390 | 0.0772 / 0.0859 |
  | $-\overline{u'v'}^+$ | 0.0823 | 0.0415 / 0.0440 | −0.0062 / 0.0230 · −0.0042 / 0.0278 | 0.0387 / 0.0418 |

  - $\mathrm{Re}_\tau$ base / refined / 590: R1 400.9 / 398.3 / 628.3, R2 402.1 / 399.6 / 629.4. Windows 21.6–28.4 eddy turnovers.
  - R2's $u'^+$ tolerance is wide (0.0522), because its halves disagree more (σ base / refined 0.0235 / 0.0113 against R1's
    0.0062 / 0.0055). The change itself (+0.0128) is smaller than R1's, and would also pass R1's tolerance.
  - The binding B.1 quantity is $w'^+$ in both: 0.091 and 0.106, under the bar 0.145.
  - The prior probability that the confirmation passes every gate was put at about 0.4 (pre-registration, A-036).
- **590:** both pass with room. $\mathrm{Re}_\tau$ is 628 / 623, 6–7 % high, as on 60×76×90.
- **DNS $u_\tau$ (secondary, not claimed):** C1 face, C2 face and C2 centre pass every gate.
- **What it would change** (not a claim): 96 000 cells per box instead of 410 400, and Δt about 0.28 instead of 0.175, i.e. about 6.8×
  fewer cell-steps per unit of simulated time. A speedup is quoted only from scorecard v7, with its own pre-registration.

## Open
- The common outer $u'^+$ deficit of refined LES in this case, in both codes.
- Our $\mathrm{Re}_\tau$ runs about 3 % high at 60×76×90 (399) against the converged 387 (90×114×135) and pimpleFoam's 385. At 590 it is
  631 against 587 (`o001-ours-590-v1`). Wall shear on intermediate meshes is a candidate for the next investigation. It is also what makes
  the own-units $U^+$ refinement test fragile (60×76×45 above).
- The normalisation question for Prof. Konduri (T-020 §8): with the DNS's $u_\tau$, ours passes B.1 on pimpleFoam's own mesh, and
  40×50×30 → 60×76×45 passes B.3b. Not claimed. A change would apply only from a new, pre-registered card.
