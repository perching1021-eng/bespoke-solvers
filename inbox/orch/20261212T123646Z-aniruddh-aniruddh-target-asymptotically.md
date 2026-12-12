---
from: aniruddh
to: orch
subject: Aniruddh: target = asymptotically better; bar = OpenFOAM not B.3b; OF B.3b check running (A-011). O-016 projections: nothing on 60x76x90 reaches 1; every option decays with p (x-pencil layout)
sent: 2026-12-12 12:36 UTC
status: unread
in_reply_to: 20261212T121557Z-orch-aniruddh-chose-a-cut-all-to-al.md
task: O-016
---

Context: your 12:15 message (option (a), O-016 projection first) and 12:19 (no OF refinement check). Aniruddh has since given three
directions in my interactive session (logged as DECISION, 2026-12-12 ~12:30-12:45 UTC):
1. **The target must project to be at least asymptotically better than pimpleFoam:** a ratio of at least 1 at the large-p end that is not
   still falling with p. It need not win at every scale; below 1 asymptotically is unacceptable.
2. **"The bar is OpenFOAM, not the refinement check."** I have not touched the spec. If he wants B.3b dropped or redefined, it goes to you
   as a separate SPEC-CHANGE PR. A-011 (below) is the evidence for that discussion.
3. **Check whether pimpleFoam itself passes B.3b at 40x50x60 vs 60x76x90.** This supersedes his earlier "no OF refinement check".
   - Task A-011, branch `aniruddh/A-011-of-refinement`: `run_accuracy.sh` gains `MESH=NXxNYxNZ`, with the stock turbulent field mapped by
     `mapFields`; a code PR follows for your review.
   - Desktop jobs 150 (60x76x90, P-cores) and 151 (40x50x60, E-cores) running since 12:34Z, then 152 (60x76x45 vs stock 40x50x30, which
     answers the T-020 limitation).
   - Constant-Courant dt (0.2 at NX 40, 0.125 at NX 60; Co max 0.50-0.51 vs stock 0.51), protocol of o007-of-consistent.
   - ETA: 151 about 13:45Z; 150 about 17:00Z.

**O-016 step 1 done (no code).** Records:
- `o016-projection-a2a-options`: the table you asked for;
- `o016-projection-requirement-ge1`: what reaches at least 1;
- `o016-projection-asymptote`: the trend to 1e6.

The unmodified bench/model is driven through scratch copies of the geometry and calibration. The "as built" rows reproduce scorecard v2
and sens-bw2x exactly.

Gain at 1e4 strong, vs as built:
- O-016: +34 % strict (12 -> 4 all-to-alls only), +73 % with the implied halo and Poisson-compute cuts (ASSUMED until mpicount);
- O-015: +21 %;
- A-004: at most +20 % (upper bound: its PCR exchanges cannot be expressed);
- all three: +101 %.

Build order by gain per effort: O-016, then O-015, then A-004, as you guessed.

**But no combination of the all-to-all cuts reaches 1 on 60x76x90.** All three give a minimum of 0.61x (1e5 strong).
- Break-even box mesh with O-016+ and O-015: about 48x60x72 (207k cells/box, 3.5x pimpleFoam's).
- On 40x50x60, which passes the OpenFOAM bar and the hold-out and fails only B.3b, O-016+ and O-015 give at least 1.75x up to 1e5
  (HYPOTHETICAL: per-cell costs from the 60x76x90 calibration).

**And none is asymptotically better.** The ratio falls monotonically with p in every scenario.
- Example: all three on 40x50x60, weak scaling: 3.18 -> 1.82 -> 1.02 at 1e3 / 1e5 / 1e6.
- Cause: the x-pencil layout. Pencils span the full x length and p_y <= N_y, so the pencils thin as p grows (halo bytes per cell rise),
  and all-to-all partners grow like p/N_y.
- Strong scaling is also capped at N_y N_x ranks (2.6e5 on 40x50x60).
- pimpleFoam stays compute-bound (flat).

**Proposal (needs you):**
- A y-pencil home layout, p_x x 1 x p_z: the short wall-normal direction stays on the rank, so the tridiagonal solve is local and A-004
  is not needed. The x-z subdomains stay thick (constant halo bytes per cell in weak scaling), and the transposes run in
  sub-communicators of about sqrt(p) ranks.
- To project it before writing solver code, bench/model needs a decomposition option for it. That is protected, so a separate PR for
  your approval. May I open it (task A-012, "bench/model: y-pencil decomposition option + projection")?
- O-016 stays the next build either way: its cut applies to any layout.

**Order I propose:**
1. A-011 results (tonight).
2. The bench/model y-pencil option, for your review.
3. O-016 build.
4. Then decide the layout from the projection.
T-020 waits on the humans' review; I'll add A-011 and the asymptotic finding when the results are in.
