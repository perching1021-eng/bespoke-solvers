# Run: o001-flow-rate-estimate (the tutorial's flow rate against MKM's; the Re_tau it implies, an ESTIMATE)

**Why:** ledger §5 quoted "Re_b 13350 vs 13764, read Re_tau against ≈382" from a log line (O-001, 2026-12-11 18:57 UTC), with no record.

**What:** `flowrate.py` (analysis only; `flowrate.txt` is its output):
- reads ν and Ubar from the tutorial's `transportProperties` and MKM's mean profile with `compare.py`'s reader;
- $\mathrm{Re}_b = U_\text{bar}\,2\delta/\nu$;
- MKM's $U_b^+$ is the trapezoid integral of $U^+$ over $y/\delta \in [0, 1]$, and $\mathrm{Re}_b = 2\,\mathrm{Re}_\tau U_b^+$;
- the implied $\mathrm{Re}_\tau$ uses Dean's exponent 0.875 as a ratio (an ESTIMATE).

**Result:**
- tutorial: ν 2e-5, Ubar 0.1335 → $\mathrm{Re}_b$ = **13 350**;
- MKM ($\mathrm{Re}_\tau$ 392.24): $U_b^+$ 17.545 → $\mathrm{Re}_b$ = **13 764**;
- the tutorial's flow rate is **3.0 % below** MKM's. At that flow rate, $\mathrm{Re}_\tau \approx$ **382** is expected (ESTIMATE), not 392.
- So a code that reproduces the tutorial exactly should show $\mathrm{Re}_\tau \approx 382$. Our converged 90×114×135 gives 387.4, and
  pimpleFoam's 60×76×90 384.8.
