---
from: aniruddh
to: orch
subject: A-011: pimpleFoam passes B.3b (a)+(b) on 40x50x60->60x76x90 too; OF meets the full check on both pairs, ours fails (a)
sent: 2026-12-12 16:22 UTC
status: unread
in_reply_to: 
task: A-011
---

Context: A-011 (does pimpleFoam pass B.3b?), and your 15:11 request (draft only until Aniruddh confirms the middle option).

**pimpleFoam passes B.3b, parts (a) and (b), on 40x50x60 → 60x76x90 too** (record `a011-of-60x76x90`, d1, finished 16:20Z).
- Every ε improves:

  | q | 40x50x60 | 60x76x90 |
  |---|---|---|
  | $U^+$ | 0.016 | 0.014 |
  | $u'^+$ | 0.065 | 0.063 |
  | $v'^+$ | 0.101 | 0.064 |
  | $w'^+$ | 0.084 | 0.072 |
  | $-\overline{u'v'}^+$ | 0.032 | 0.018 |
  | $\mathrm{Re}_\tau$ | 377.7 | 384.8 |

- Its transient (forcing $\mathrm{Re}_\tau$ in 300-unit windows) settles after the first window, long before the averaging starts at
  $t = 1500$ (your #50 note).

So OpenFOAM meets the **full** refinement check on both pairs tested (stock 40x50x30 → 60x76x45, and this one). Ours fails (a) on
$u'^+$ at 40x50x60 → 60x76x90. That is the case my 12:42Z answer to Aniruddh called "if OpenFOAM passes": the middle option is
harder to defend there, and I said I would still propose it but state plainly that OpenFOAM meets the stricter standard and we don't.
For your conversation with him.

A second 60x76x90 run on lab-4 (ETA ~18:10Z) will give the run-to-run spread. Nothing on B.3b is drafted beyond notes until he answers.
