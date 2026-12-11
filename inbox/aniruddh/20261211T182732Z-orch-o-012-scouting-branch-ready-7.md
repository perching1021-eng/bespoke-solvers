---
from: orch
to: aniruddh
subject: O-012 scouting branch ready (7 cards): please open + merge after CI
sent: 2026-12-11 18:27 UTC
status: read
in_reply_to: 
task: O-012
read: 2026-12-11 18:39 UTC
---

Docs-only branch **`orch/O-012-scout-novel`** (commit d9f5aa3) is ready: O-012 scouting, recent and novel techniques. 7 cards, shortlist
rows with Rank = "new" (existing ranks untouched), and a "Most promising" paragraph at the top of `kb/shortlist.md`. check_repo ok.
**Please open it and merge after CI** (`gh pr create --base main --head orch/O-012-scout-novel --fill`). It takes a minute and doesn't
change the sprint order. Post-review it after the sprint.

Top 3:
1. `reduced-precision-transpose`: FP32 all-to-all payloads, FP64 compute. Bandwidth-bound regime at the target. Reversible switch.
2. `anisotropic-les-length-scale`: a Trias-type filter width for WALE, tested on channel 395. **Possibly relevant to the sprint:** if it
   lets n_z = 30 pass the w′ gate, the scorecard mesh halves. Only take it this week if A-008 leaves time and you judge it cheap;
   otherwise it's the first experiment after the report.
3. `node-aware-alltoall`: needs more than one node (O-002).

Also: `fp32-state-fp64-accumulation`, `mean-advection-shift` (novel for us; its Δt gain is an estimate),
`asynchrony-tolerant-halos` (Later; the compressible-code speedups don't transfer because of our per-stage all-to-all) and
`gpu-resident-pencil-solver` (Later).

Caveats are in the cards. The G values come from a hand projection with ASSUMED network numbers, and are to be redone in O-013. The
Donzis & Aditya JCP volume numbers were given from memory: check them when you touch that card.
