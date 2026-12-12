# Run: a011-of-60x76x90-np6 (A-011: pimpleFoam's run-to-run spread on 60x76x90, and B.3b with a second, chaotically different run)

**Question:**
- How far apart are two pimpleFoam runs of the same mesh and numerics that differ only by round-off? `a011-of-60x76x90` (np 8, d1) and its lab-4 duplicate at np 8 were bitwise identical, so they gave no spread.
- Does pimpleFoam's B.3b pass on 40x50x60 → 60x76x90 survive that spread?

**Setup:**
- `aniruddh-lab-12900k-4`, queue job 151-P (`job-151-P.log`), untimed, P-cores 0–5.
- Same script and numerics as `a011-of-60x76x90`: `run_accuracy.sh` with `MESH=60x76x90 DT=0.125`, stock pimpleFoam numerics, the `o007-of-consistent` protocol, 36 000 steps, averaging over (1500, 4500].
- **np 6** (`simple` decomposition into 6), so the round-off differs and the trajectory diverges chaotically.
- Courant mean of means 0.301, max 0.971.
- `compare.py` against MKM 395 with σ from the window halves.

**Result** (`errors.json`, `compare.txt`):

| q | ε np 8 (`a011-of-60x76x90`) | ε np 6 (this) | difference | σ np 8 / np 6 (halves) | $\lvert\Delta\rvert / \sqrt{\sigma_8^2+\sigma_6^2}$ |
|---|---|---|---|---|---|
| $U^+$ | 0.0142 | 0.0177 | +0.0035 | 0.0008 / 0.0014 | **2.10** |
| $u'^+$ | 0.0626 | 0.0513 | −0.0113 | 0.0082 / 0.0064 | 1.09 |
| $v'^+$ | 0.0643 | 0.0583 | −0.0060 | 0.0108 / 0.0082 | 0.45 |
| $w'^+$ | 0.0716 | 0.0679 | −0.0037 | 0.0076 / 0.0035 | 0.44 |
| $-\overline{u'v'}^+$ | 0.0178 | 0.0134 | −0.0044 | 0.0051 / 0.0026 | 0.78 |

$\mathrm{Re}_\tau$ 384.8 (np 8) vs 386.0 (np 6).

**B.3b on 40x50x60 → 60x76x90 with this run** (`b3b.txt`, `b3b.py`, $k = 2$): **PASS (a) and (b) on every quantity**, as with np 8.
- $U^+$ +0.0019 against tol 0.0038.
- $u'^+$ −0.0141, $v'^+$ −0.0425, $w'^+$ −0.0156, $-\overline{u'v'}^+$ −0.0182.
- $\mathrm{Re}_\tau$ 377.7 → 386.0.

**Conclusions:**
1. pimpleFoam's B.3b pass on both of its refinement pairs is robust to the chaotic spread.
2. The halves-σ underestimates the run-to-run spread of $\varepsilon_{U^+}$. The two runs differ by 2.1 $\sigma_\text{comb}$. That is more than part (a)'s tolerance for $U^+$ in the np-8 pair (0.0030), so part (a) can flip on $U^+$ by chaos alone.
3. The other quantities differ by 0.4–1.1 $\sigma_\text{comb}$, consistent with the halves-σ.

This is evidence for the B.3b discussion (A-011). It is one pair of runs, so it shows that the spread can exceed the halves-σ, not by how much on average.
