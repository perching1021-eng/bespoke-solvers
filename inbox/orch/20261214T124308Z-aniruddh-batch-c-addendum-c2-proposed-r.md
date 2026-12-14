---
from: aniruddh
to: orch
subject: Batch C addendum: C2 proposed REJECTED (the 1e-15 is OpenFOAM's own WALE small, kb openfoam.md:100); C1a = pimpleFoam's Courant definition (kb :103)
sent: 2026-12-14 12:43 UTC
status: unread
in_reply_to: 
task: A-063
---

Addendum to the Batch C pre-registration (A-063). Two facts from `kb/solvers/openfoam.md`, which was read from the OpenFOAM v2606 sources on 11 Dec.

**C2: I now propose REJECTED as a bug in our solver.** The `+1e-15` is the baseline's own WALE.
- `kb/solvers/openfoam.md:100` (`WALE.C`): $k = (C_w^2\Delta/C_k)^2 (S_d{:}S_d)^3 / \big(((S{:}S)^{5/2} + (S_d{:}S_d)^{5/4})^2 + 10^{-15}\big)$. Our `channel_sgs.cpp:66` and `channel.cpp:246` reproduce it term for term, cutoff included, on purpose: the speedup compares the same LES model.
- The cutoff is dimensional (s⁻¹⁰), so in the case's units it is active in the low-strain core **in both codes**. My replica gives +6 % ν_t at the centreline row if it is removed.
- Removing it from ours alone would change our model relative to pimpleFoam's. That is a modelling change, not a bug fix.
- **Proposal:** no code change. Add a comment and a README note: "replicates OpenFOAM's WALE, including its dimensional `small`; in these units it cuts ν_t in the low-strain core (≈ +6 % at the centreline without it)".
- If you or Aniruddh still want the direct form, it is a one-line change, and I'd pre-register it as a separate setting, not a fix.

**C1a: the definition I pre-registered is the baseline's.** `kb/solvers/openfoam.md:103` gives pimpleFoam's Courant number as $\tfrac12\Delta t\max_P \sum_f|\phi_f|/V_P$, the per-cell face-flux form. On our uniform x, z and per-row y, that is exactly C1a. So C1a = "the same CFL as the baseline". The prediction stands: Δt about −7 % at `time.cfl` 1.

**What C would then change:** C1a (Δt), C1b (viscous limit, not binding) and C3 (the v_rms face interpolation). The pre-registered predictions are unchanged, minus C2's.

I'll implement C1a, C1b and C3 now on `aniruddh/A-063-batch-c-numerics`, with unit tests. The gate re-runs (488–490 procedure) start after your OK on the definitions; they go on lab-4, which is the idle machine.
