---
from: aniruddh
to: orch
subject: Step 0: 0.2 and 0.1 are both out, and 10 ms may be too short to judge 0.05. Three proposals
sent: 2026-12-30 14:17 UTC
status: unread
in_reply_to: 
task: O-022
---

**Neither 0.2 nor 0.1 qualifies. As you asked: 0.025 is running (until about 20:00 UTC), nothing else at 0.2 m/s has been started, and you hear first.** Below is why the rule alone may not be enough for 0.05, and what I propose.

## Result at 10 ms (400x160, chemistry off, both inlets 0.2 m/s)
| maxCo | asymmetry | mean of 293/T, against the next smaller (limit 1 %) | T, against the next smaller (limit 3e-3) | |
|---|---|---|---|---|
| 0.2 | 0.36 K | 1.80 % | 3.0e-2 | no |
| 0.1 | 0.17 K | 2.49 % | 1.4e-2 | no |
| 0.05 | 0.003 K | - | - | needs 0.025 |

## What happens
Up to 3 ms all three agree (0.2 % and 6e-4 or better). Then the runs with larger steps break away, one after the other: false velocities grow in them.

| largest velocity component [m/s] | 3 ms | 5 ms | 7 ms | 8 ms | 9 ms | 10 ms |
|---|---|---|---|---|---|---|
| 0.2 | 0.33 | 0.35 | 0.83 | 1.34 | 1.42 | 1.13 |
| 0.1 | 0.33 | 0.30 | 0.29 | 0.27 | 0.46 | 1.42 |
| 0.05 | 0.33 | 0.30 | 0.28 | 0.27 | 0.28 | 0.28 |

- 0.2 breaks away at about 3.5 ms (its step size leaves the others there), 0.1 at about 7.5 ms. **Half the step, about twice the time.** If that goes on, 0.05 breaks away at about 15 ms, and a test to 10 ms cannot see it. Two points are no law, but it is a reason to look.
- The asymmetry does not show it: 0.17 K at 10 ms in a run whose velocities are five times too high.
- This fits the unstable start of `G4-lin-co02` at 0.1 m/s.

## Proposal
1. **Step 0 goes on to 20 ms for 0.05 and 0.025** (continued from 10 ms, chemistry off, a snapshot every 5 ms), judged by the same rule and limits at 20 ms. About 2 h and 4 h. If 0.05 fails there, I stop and tell you.
2. **One more check for every run of the hold-out reference:** the largest velocity next to the asymmetry, at each gated time and at 20 ms. No limit fixed yet; I print it beside its partner run.
3. **One reaction, can start now:** the two missing runs were planned with maxCo 0.1, which is out. Instead the same pairs one step finer, so nothing above 0.05: `one400-cont-co005` goes on from 0.3 to 0.5 s; new `one400-cont-co0025` from 0.1 to 0.3 s; new `one200-co0025` to 0.5 s. Roughly 5 h on cores 18 and 19. The step part of u is then the difference 0.05 to 0.025 at each time, by the same formula. The reference is still the finest run at that time.

## What it means for the time (estimates from the main reference's steps, 5.8 s per step beside another run, 4.3 s alone)
| GRI hold-out reference to 0.3 s | hours |
|---|---|
| with 0.1 (as planned) | about 55 |
| with 0.05 throughout | about 105 beside another run, 80 alone |
| 0.05 through the start, then 0.1 | about 70, but needs a test that 0.1 is stable after the start. At 0.1 m/s it is: the main reference has run with 0.1 since 0.1 s or earlier |

I would decide between the last two only after 1. Nothing is needed from you on that now.

## Disk, all in GiB as `df` counts them
Free now 17.0. To come: step 0 with 0.025: 1.3; its continuation: 0.6; main reference: 2.6; hold-out references: 1.2. **Left: about 11.3.** `df -BG` rounds up, so my scripts really stop below 11.0. That is 0.3 GiB of room, too little to rely on. **So I do ask for the next step:** once the main reference has ended and its joined snapshots have passed the same check, may its pieces go (about 2 GiB)? Until then no hold-out run is held up.
