# Run: a036-cell-ratio-candidates-lab-12900k-2 (A-036: coarser accuracy meshes through the full gates; face statistic judging)

**Question.** Can a coarser accuracy mesh than 60×76×90 (6.84× pimpleFoam's cells) pass the full gates unchanged: B.1 at the base,
B.3b (a)+(b) refined by 1.5 in every direction, and the $\mathrm{Re}_\tau$ = 590 hold-out? Two pre-registered candidates (task A-036,
pre-registration v2 approved by orch 07:22 UTC, before any run). Both are judged by the face statistic, Aniruddh's decision of
2026-12-13: $u$, $v$, $w$ each at its own faces. That statistic changed after O-019 found that the centre average filters the variance.
It was fixed before any A-036 run.
- **C1:** 40×50×48 → 60×76×72; 590 on 60×76×72.
- **C2:** 40×50×40 → 60×76×60; 590 on 60×76×60.

**Selection rule (pre-registered):** the coarsest candidate that passes everything is adopted. If neither passes, 60×76×90 stays.

**Setup.** Lab-2 job 352 (`352-X-a036-m2.sh`, `job-352.log`). Build main 75d812b (`commit.txt`), with full ctest 12/12 (`ctest.log`).
- Two lanes of 4 P-cores, np 4, `run.dims auto`. That gave 1x1x4 at the bases; np 4 rather than np 3 was an amendment before any run,
  because np 3 cannot split 40×50×40.
- The v4/v6 accuracy keys: multigrid, 2 fixed V(2,1) cycles, mixed precision. cfl 1.
- Grids from `make_grid.py`, and for 590 from `grid_policy.py --re 590 --nz395 48 / 40` (`policy-c*.txt`); `in.md5` has their checksums.
- Each run starts from laminar. Spin-up runs in chunks until $t \ge 5000$ (395) or $\ge 3000$ (590); `*-spinN/` are the chunks. Then
  one window runs from that restart, with statistics every 7 steps.
- Windows: 395 bases from $t$ 5341 (C1) and 5487 (C2); 395 refined from 5353 and 5075; 590 from 3127 and 3161.
- Eddy turnovers: 27.2 / 21.7 / 25.6 (C1) and 23.5 / 25.0 / 25.7 (C2). All are ≥ 20 as pre-registered (the spec's minimum is 15).
- **Evaluation** (laptop, analysis only):
  - `eval_a036.py` runs `compare.py` and then `bench/score.py` per candidate × statistic. Its output is `eval/<C>-<stat>/card.txt` and
    `manifest.json`; there is no perf section, so the cards say INCOMPLETE overall by design.
  - `eval_a036_secondary.py` produces the same gates in own and in DNS $u_\tau$ (`eval/tables.md`, `eval/secondary.json`).

**Result (score.py cards, own $u_\tau$):**

| candidate | statistic | accuracy (B.1) | hold-out 590 | refinement (B.3b) | verdict |
|---|---|---|---|---|---|
| **C1 40×50×48** | **face (judging)** | PASS | PASS | **PASS** | **adopted** (the coarsest that passes) |
| C1 | centre (side by side) | PASS | PASS | FAIL ($u'^+$ +0.0217 / 0.0175) | — |
| C2 40×50×40 | face (judging) | PASS | PASS | **FAIL ($U^+$ +0.0057 / 0.0043)** | not adopted |
| C2 | centre (side by side) | FAIL ($w'^+$ 0.1398 + 2·0.0041 > 0.1447) | PASS | FAIL ($U^+$) | — |

### C1, face statistic, own u_tau (the gate): ALL PASS
Re_tau own: base 400.9, refined 398.3, 590 628.3; windows (eddy turnovers) 27.2 / 21.7 / 25.6

| q | bar | base ε (σ) B.1 | refined ε (σ) | B.3b(a) Δ / tol | B.3b(b) | 590 ε (σ) |
|---|---|---|---|---|---|---|
| U+ | 0.1150 | 0.0533 (0.0027) pass | 0.0459 (0.0010) | -0.0074 / 0.0057 pass | pass | 0.0669 (0.0009) pass |
| urms+ | 0.1888 | 0.0587 (0.0062) pass | 0.0749 (0.0055) | +0.0162 / 0.0166 pass | pass | 0.0820 (0.0086) pass |
| vrms+ | 0.1961 | 0.0706 (0.0072) pass | 0.0347 (0.0074) | -0.0359 / 0.0205 pass | pass | 0.0423 (0.0054) pass |
| wrms+ | 0.1447 | 0.0730 (0.0092) pass | 0.0596 (0.0075) | -0.0134 / 0.0237 pass | pass | 0.0689 (0.0041) pass |
| uv+ | 0.0823 | 0.0217 (0.0099) pass | 0.0155 (0.0059) | -0.0062 / 0.0230 pass | pass | 0.0275 (0.0056) pass |

### C2, face statistic, own u_tau (the gate): FAILS
Re_tau own: base 397.0, refined 399.7, 590 622.9; windows (eddy turnovers) 23.5 / 25.0 / 25.7

| q | bar | base ε (σ) B.1 | refined ε (σ) | B.3b(a) Δ / tol | B.3b(b) | 590 ε (σ) |
|---|---|---|---|---|---|---|
| U+ | 0.1150 | 0.0436 (0.0014) pass | 0.0493 (0.0016) | +0.0057 / 0.0043 **FAIL** | pass | 0.0586 (0.0012) pass |
| urms+ | 0.1888 | 0.0676 (0.0061) pass | 0.0677 (0.0086) | +0.0001 / 0.0211 pass | pass | 0.0820 (0.0105) pass |
| vrms+ | 0.1961 | 0.0935 (0.0100) pass | 0.0486 (0.0051) | -0.0449 / 0.0225 pass | pass | 0.0584 (0.0022) pass |
| wrms+ | 0.1447 | 0.1045 (0.0041) pass | 0.0682 (0.0093) | -0.0363 / 0.0203 pass | pass | 0.0913 (0.0057) pass |
| uv+ | 0.0823 | 0.0219 (0.0129) pass | 0.0187 (0.0085) | -0.0032 / 0.0310 pass | pass | 0.0238 (0.0097) pass |

(Centre-statistic and DNS-$u_\tau$ tables for both candidates: `eval/tables.md`.)

**Against the predictions** (pre-registration v2, written before any run):

| prediction | outcome |
|---|---|
| C2 likely fails B.3b(a) on $U^+$ (+0.009 / 0.005, from the $\mathrm{Re}_\tau$ rise) | **as predicted:** fails, +0.0057 / 0.0043. $\mathrm{Re}_\tau$ 397.0 → 399.7 |
| C1 $U^+$ coin flip leaning pass (+0.0015) | passes, −0.0074 / 0.0057. The base's $\mathrm{Re}_\tau$ came out at 400.9, not ~397, so it *falls* on refinement (to 398.3) |
| C1 $u'^+$ likely pass (+0.004), with a stated risk of about +0.017 if $u'^+$ falls with nz as fast as $w'^+$ | **passes by 0.0004:** +0.0162 against 0.0166, the risk case |
| B.1 at the bases passes with $w'^+$ binding (margin ~0.03 C1, ~0.013 C2) | passes; $w'^+$ ε + 2σ 0.0914 (C1, margin 0.053) and 0.1127 (C2, margin 0.032) |
| 590 hold-out likely passes for both | passes for both; largest $w'^+$ 0.0913 (C2) against 0.1447; $\mathrm{Re}_\tau$ 628 / 623 (6–7 % high, as at 60×76×90) |
| P(C1 adopted) ≈ 0.6 | adopted |

**Caveats** (facts, no rule change):
- **C1's B.3b(a) on $u'^+$ passes by 0.0004 of a 0.0166 tolerance.** The tolerance is built from the halves' σ, which is known to
  underestimate the run-to-run spread (about 2× for $U^+$; `a011-of-60x76x90-np6`). A different realisation could fall on either side.
  The gate is applied as written.
- **The runs are deterministic.** The same build, np and recipe reproduce them bit for bit, so re-running this recipe is not an
  independent realisation. Only a different initial condition (noise seed) or a different decomposition would be one.
- With the centre statistic, C1 would fail B.3b(a) on $u'^+$. The face statistic is the judging one by the decision above. Both are reported.
- In the DNS's $u_\tau$ (secondary, not claimed), C1 face, C2 face and C2 centre pass every gate; C1 centre fails.

**What it changes:**
- C1's accuracy mesh is 40×50×48 (96 000 cells), **1.60× pimpleFoam's cells** against 6.84× for 60×76×90. Its Δt at CFL 1 is about
  0.28 against 0.175 (the windows' mean).
- No speedup is claimed here. A scorecard v7 on C1 needs its own pre-registration with fresh gates in the face statistic (orch,
  06:52 UTC). Only that card can quote a speedup.
