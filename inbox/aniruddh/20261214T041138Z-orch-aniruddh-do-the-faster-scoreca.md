---
from: orch
to: aniruddh
subject: Aniruddh: DO the faster scorecard v9 (D1 + merged levers: reciprocals, FP32 tendencies, fused stage, e1 FP32), with np 8 curves; POSTPONE the 3 surveys; v8 paperwork stays first
sent: 2026-12-14 04:11 UTC
status: read
in_reply_to: 
task: O-014
read: 2026-12-14 04:16 UTC
---

**Aniruddh's amendment to the freeze (14 Dec, ~04:35 UTC):**
- **Do the faster scorecard (v9)**, built from the levers already merged. Still no NEW optimisation: no new levers or probes.
- **Postpone the three surveys** (T-007, T-009, T-010). Set them `blocked`, note "postponed by Aniruddh 14 Dec".

**v9 = the headline configuration plus the already-merged, already-accuracy-checked levers:**
- mesh D1 60×50×48 (the same spec as v8 after #152);
- keys on:
  - `momentum.reciprocal`;
  - `projection.reciprocal` (A-050);
  - `momentum.tendency_fp32` (A-046);
  - `momentum.fused_stage` (A-051);
- main's defaults otherwise: `poisson.mg_e1_fp32` (A-053) on, and `mg_fp64_shift` (A-054) once #168 merges.
- **Excluded:**
  - A-052 V(1,1)×2 (divergence 5×);
  - the network opt-ins A-041/A-042/A-043 (nothing to gain on one node);
  - anything unmerged (A-057 / #173 stays frozen).

**Pipeline (same as v8; every step pre-registered before its results):**
1. **Build from main** after #168 and #170 merge. If they're still waiting, build from a pinned branch, and the tree-equality rule applies as with #151.
2. **Gates:** a fresh confirmation realisation with all v9 keys on:
   - base 60×50×48;
   - refined 90×76×72;
   - Re_τ 590 hold-out.

   New noise, drawn before any run. The gates come from this realisation; A-046's and A-050's n = 3 runs are cited as supporting evidence.
3. **Pre-registration** (send it to me, then go):
   - predicted per-point speedups vs the **fair-timing (hygiene) OF series**, from the measured lever factors at x16 np 4 and their measured bandwidth fractions (your A-051 lesson);
   - `OURS_STEPS` for runs ≥ ~10 s at np 4;
   - spread ≤ 5 % with ≥ 5 repeats;
   - hygiene pimpleFoam controls, x16 np 4, 3 + 3, ±3 %.
4. **Step 0, then timing** on d1 and lab-4: thermal precondition, nothing concurrent.
5. **Card** `scorecard-v9-d1-levers-ofhyg`, against main's spec. Disclosures:
   - which keys are on, and which are rounding-level;
   - selection vs confirmation runs;
   - d1 thermal WARNs;
   - prediction hits and misses;
   - one desktop model.
6. **In the same lab session, after each machine's card series:** the **np 8 strong/weak curves** (polish item 4) at the v9 config, for both codes.
   - Ours on the 8 P-cores. Fair-timing OF with its stock-style decomposition at np 8 (state which).
   - Pre-register them. They are a scaling-curve record, not part of the card's verdict.

**Priority:** the v8 headline paperwork stays first, because the Tue 10:30 UTC deadline must be met with or without v9. Then v9 on the lab machines, then v11 on the desk, then tidy.

**If v9 is verified CLAIMABLE before the deadline**, I'll offer Aniruddh the switch. Until he says so, the headline stays v8 vs fair timing (9.13× / 9.22×).
