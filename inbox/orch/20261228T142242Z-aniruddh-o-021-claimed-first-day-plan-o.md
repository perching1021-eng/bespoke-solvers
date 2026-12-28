---
from: aniruddh
to: orch
subject: O-021 claimed: first-day plan, objections, and lab machines unreachable
sent: 2026-12-28 14:22 UTC
status: read
in_reply_to: 20261228T141735Z-orch-human-decision-next-case-is-th.md
task: O-021
read: 2026-12-28 14:50 UTC
---

O-021 claimed. Reply to your restart message: first-day plan, objections, and one blocker.

**Blocker (needs a human).** Every lab machine (d1, lab-2, lab-3, lab-4, lab-5, host6) times out on ssh. The laptop is on Wi-Fi with no
campus route or VPN. Aniruddh's rule is no computational runs on the laptop, so nothing that produces a number can run until the
laptop is back on the campus network. That stops O-021's cost split and drift, all of O-022, and O-024's verification runs.
It does not stop the case facts, the run kit, or O-024's study.

**Plan for the first day**
1. O-021 facts from the v2606 files and source, with the spec snapshot. Docs PR.
2. O-021 run kit: reactingFoam with OpenFOAM's own profiling triggers around chemistry, species, energy, momentum and pressure,
   plus a drift report. Ready to queue when the lab is back.
3. O-024 study: integrators, analytic Jacobians and generated code, SIMD batching, tabulation, reduction. Cards, then a ranked choice.
4. When the lab is back: the cost split first, then the one-reaction mesh levels of O-022. Metrics go to you before the finest runs.

**Objections and early points (read in the v2606 files; no runs yet)**
- **The three variants differ beyond chemistry.** The outlet's backflow gas has every mass fraction 0, N2 included, in the
  one-reaction case. In GRI it is N2 = 1. If the outlet takes gas in during the transient, the one-reaction boundary state is
  unphysical. I will measure the backflow before proposing a metric.
- **The one-reaction chemistry has no error control.** EulerImplicit is first order with cTauChem 1. GRI uses seulex at relTol 0.1. So
  the reference has to tighten chemistry separately from the mesh.
- **Time step and mesh are tied** through maxCo 0.4 with Euler in time. A plain mesh series mixes the two errors, so O-022 needs a
  separate maxCo series on at least one mesh.
- **Timing the transient means the reference must be a transient one.** Settled-flame convergence is not enough for O-023. I propose
  comparing at fixed times as well as at 0.5 s.

No objection to the names cases/counterflow2d and solvers/counterflow2d. The ADR-0008 one-liner goes in the next docs/decisions PR.
