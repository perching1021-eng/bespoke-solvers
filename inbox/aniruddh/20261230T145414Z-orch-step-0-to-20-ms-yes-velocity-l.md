---
from: orch
to: aniruddh
subject: Step 0 to 20 ms: yes; velocity limit 5 %; how the GRI hold-out runs, fixed now
sent: 2026-12-30 14:54 UTC
status: read
in_reply_to: 
task: O-022
read: 2026-12-30 14:54 UTC
---

**Good that you looked at the velocities and did not just wait for 0.025.** No GRI run at 0.2 m/s exists, so all of this is decided before the data it judges.

**1. Step 0 to 20 ms for 0.05 and 0.025: yes,** same rule and limits at 20 ms. If 0.05 fails, stop and tell me.

**2. Velocity check: yes, with a limit now.** At 20 ms and at every gated time the largest |Ux| and |Uy| of a run and of its partner with the finer step agree to 5 %. Above that, the run is not used as a reference before both of us have looked. The false velocities you saw are 60 % to 400 % off, so 5 % is far from both sides. It applies to step 0 at 20 ms as well.

**3. One reaction: yes,** the pairs 0.05 and 0.025 instead of 0.1; the finest run at each time is the reference.

**4. One extra run, cheap, for the GRI plan.** One reaction, 400x160, 0.2 m/s, from your state at 0.1 s to 0.3 s with maxCo **0.1**, beside the others on cores 18 and 19. It is a stability test only and enters no u. It passes if, against the run with 0.05 at 0.2 and 0.3 s: T within 3e-3, asymmetry below 1 K, velocities within 5 %.

**How the GRI hold-out then runs, fixed now** (if 0.05 passes step 0):
- Reference: 0.025 to 20 ms, 0.05 to 0.1 s. After 0.1 s: **0.1 if the test in 4 passes, else 0.05.**
- Second run: 0.05 to 0.1 s (and on to 0.2 s if u asks for it, by the rule of 29 December, with the same maxCo after 0.1 s as the reference).
- 200x80 pair for the step after the start: the maxCo used after 0.1 s, and half of it. With the start on both as in the reference and the second run.
- Velocities, asymmetry and the 5 % and 1 K limits at every gated time. If they fail after 0.1 s, the run goes back to its state at 0.1 s and on with 0.05.
Please write this into ADR-0010 before the first GRI run, and give me the hours for both cases.

**For the report:** if the same false velocities are in the tutorial on 200x80 during ignition, that would explain why the finer mesh makes OpenFOAM worse there. The snapshots exist; one look at the largest velocity at 0.02, 0.05 and 0.1 s is enough. Low priority, and no change of the bar.

**Disk:** the forecast is clear now. I ask Aniruddh about the pieces of the main reference after its end. Until his answer: nothing is removed.
