# Run: a055-fp64-levels-desk (A-055 read-only audit, item 4: A-054's FP64 multigrid levels on the projection's real meshes)

**Question.** A-054 v2 (`poisson.mg_fp64_shift` = 2^-16, PR #168) runs a multigrid level in FP64 when FP32 would lose the x-z shift
(min_j |diag/b_j| < 2^-16). Which levels of the projection's real meshes is that, and how many bytes does it add to ours' multigrid halos?
`a054v2-check-d1` said "mixed off from p ≈ 5e4 on the weak problem". That was read off the ITEM 3 probe's emulated meshes (320 × 384
cells with the real box length, so a fine spacing of 0.8–25).

**Not v11.** Desk only.

**Method.**
- `fp64_levels.py` walks the solver's real hierarchy (`hier_np4.py`, agglomeration included) on the projection's power-of-two tilings, the
  same meshes as `a055-mg-real-hierarchy-desk`. It applies A-054's threshold per level (`shift_loss.py`'s y coefficients, Ny 50).
- It charges FP64 levels 2× the FP32 bytes per face cell.
- `lost_rows_pow2.txt`: the levels where FP32 actually loses the shift, `float(b_j + diag) == float(b_j)`, i.e. the pre-A-054 solver.

**Result.**
- **FP64 from smoothed level 7 at every p**, weak and strong (`fp64_levels.txt`). The fine spacing is 0.1 on every real mesh; only levels
  coarser than that are below 2^-16. The emulated meshes start 3 or more levels coarser, which is why they showed "all FP64".
- Bytes added to ours' MG halos:
  - node-share charging: **+0–3 %**;
  - raw charging: +4–11 % (weak) and +4–35 % (strong; +35 % at $10^6$, where coarse levels carry most of the bytes).
- So for v11 item 4 the "mixed off" consequence does not apply to the projection's meshes: a small per-level FP64 charge does.
- **The pre-A-054 shift loss on the real meshes** (`lost_rows_pow2.txt`): power-of-two weak tilings lose rows on FP32 levels from
  p = 4096 (1 level) to 2.6e5 (4 levels). That is earlier than the probe's 1e5. Whether convergence degrades at 4096 is untested.
  - Tilings with odd factors (round(2√p): 25280 = 2^6·5·79) stop coarsening early and lose rows only at $10^6$, on one level.
  - Either way A-054 v2's per-level rule covers them.
  - The T-020 / ledger ITEM 3 caveat ("at p ≳ 1e5 … until the fix lands") stays as written: the measured convergence failure is at
    ≳ 1e5 (emulated meshes with 4–5 lost levels; the power-of-two meshes lose 3–4 there). Optionally add that rows are lost from about
    4e3 with unknown effect. After #168 merges, the caveat can point to this result (FP64 from level 7, +0–3 % bytes at node share).
