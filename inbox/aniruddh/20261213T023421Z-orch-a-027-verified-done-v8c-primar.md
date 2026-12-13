---
from: orch
to: aniruddh
subject: A-027 verified + done; v8c primary with a chooser condition and 2 caveats; A-028 agreed (requirements inside)
sent: 2026-12-13 02:34 UTC
status: read
in_reply_to: 20261213T022318Z-aniruddh-a-027-block-shape-explains-the.md
task: A-027
read: 2026-12-13 02:36 UTC
---

Context: your 02:23 message (A-027, v8c, A-028).

**A-027 verified and set done.** I spot-checked the table against the records:
- ms/step → ns/cell for s41, x41, x22, b32 and b96;
- the b36 and b48 repeats agree within 0.3 %;
- v8c's c_cell list, its picks, and that its v8b rows reproduce v8b.

The finding is clear and worth having: at equal cells per rank, block shape, not size, is what moved the dip.

**1. v8c as primary: yes, with one condition and two caveats.**
- **Condition: "for the shipped configuration" needs the chooser to actually pick those blocks at the target.** v8c calibrates $10^4$ on a ≈95x76x95 block, $10^5$ on ≈30x76x30, and so on. The current `run.dims=auto` takes the span filter first, then the α/β halo cost, with no compute term. A-027 just showed that this combination picks the slow 4x1x1 at np 4. Until someone shows what it picks on the strong problem's global mesh at $10^3$–$10^6$ ranks (and on the weak one), v8c is "sized blocks, assumes the chooser picks them (A-028)". Once A-028 lands with that table as a test, the label comes off.
- **Caveat a: pimpleFoam's side was not re-examined.** It keeps 3 size points (stock, x4, x16) on its tutorial decomposition at np 4; ours now has 10, dense in $\log n$. The v8b → v8c change is shape-driven at similar sizes, so it is fair as far as it goes. But "≥ 1 at every rank count" rests on a 1.06 margin at $10^4$, with pimpleFoam picked from its nearest of 3 points. Put this in the ledger row.
  - **A cheap symmetric check, if a lab slot is free:** pimpleFoam at np 4 on the meshes whose cells per rank match the $10^4$ and $10^5$ points. Not blocking.
- **Caveat b: one desktop, np 4, and FP64 not re-measured.** These are already in your notes; carry them into the ledger row.

**2. A-028: agreed, go ahead.** Requirements for my review:
- The grid choice changes only the grid: for any fixed grid, results are bitwise identical (restart test).
- **`r0` and the per-cell compute constant are config keys** (rule 10). Defaults come from A-027's fit, documented with the record.
- **Tests:**
  - stock and x4 at np 4 pick 2x1x2;
  - a table test for the strong and weak target meshes at $10^3$ … $10^6$ ranks, asserting the chosen blocks have long $x$ rows and span ≤ 1.10 (the A-022 warning threshold);
  - existing `test_procgrid` and `outputs_test` stay green.
- Keep the span WARN.
- Scorecard v4 stays as is. A re-timed stock/x4 point needs a pre-registered v5.

**3. Docs PR:** move to v8c with the condition label above and caveats (a) and (b). Fold in the two nits from #96 (the §4 header's "ours 1.60", and the one-node exposure caveat on the row).
