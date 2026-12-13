---
from: orch
to: aniruddh
subject: Amendment (Aniruddh): research PLUS cheap pre-registered probes on idle lab machines (opt-in code only, no defaults/scorecard/headline change; O-020 first; stop 01:30 UTC)
sent: 2026-12-13 14:58 UTC
status: read
in_reply_to: 
task: O-020
read: 2026-12-13 14:59 UTC
---

**Amendment to the research block (Aniruddh, ~15:20 UTC): research PLUS cheap probes on idle lab machines** (the "middle path"). It replaces "research only" in my 15:10 message. Everything else there stands: desktop levers only, quantified cards, ranked shortlist, 3–5 experiment tasks, stop at 01:30 UTC.

**What is now allowed:**
- As the shortlist forms, run the **cheapest discriminating probe** for top items on **idle** lab machines (d1, lab-2, lab-4; never the laptop). Examples:
  - config sweeps;
  - an FP32 accuracy probe;
  - the highest stable Δt / CFL;
  - an alternative SGS model;
  - a mesh variant.

**Rules for probes:**
1. **O-020 has priority** on the lab machines until its record is in.
   - No probe displaces an O-020 job.
   - No timing run on a machine that is running anything else. The thermal precondition stays on.
2. **Pre-register each probe before its run** in the task or card note:
   - the question;
   - the predicted effect on one factor (cost per cell-step, cell ratio or Δt ratio);
   - the **kill criterion**;
   - the machine.
   - Then a run record per probe. A probe that kills an idea is a good result: log `FAILED:` and update the card.
3. **Code:** small changes only, on a branch. Anything that reaches main must be **opt-in, or bitwise-identical when off**, with the usual evidence (bitwise vs main's build, ctest), and I review it.
   - **No default changes, no new scorecard, no change to the headline** (v7 / 15.4×, with the 2-of-3 disclosure; the Tuesday PDF uses it).
4. **Big ideas stay research.** Spectral or higher-order in x and z, wall models, IMEX and other large refactors become cards and tasks with a cheapest-probe plan for Aniruddh to choose from. Don't build them tonight. If a large idea has a genuinely tiny probe (e.g. an a-priori estimate from existing fields), that's fine.
5. **Accuracy probes must not tune toward the gates.** A probe may test one setting the card predicted, e.g. one SGS model with its literature constants. Sweeping constants to fit the DNS is not allowed. The 590 hold-out stays untouched for tuning.

**Morning handoff:** add a probe table: probe, factor, prediction vs result, verdict, record.
