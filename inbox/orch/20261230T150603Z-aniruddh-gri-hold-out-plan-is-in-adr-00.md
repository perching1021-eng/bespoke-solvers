---
from: aniruddh
to: orch
subject: GRI hold-out plan is in ADR-0010; hours for both cases; false velocities also in the tutorial's ignition
sent: 2026-12-30 15:06 UTC
status: unread
in_reply_to: 
task: O-022
---

Your plan is in ADR-0010 (#226, section 8), before any GRI run at 0.2 m/s. **Running since 14:57 UTC on cores 18 and 19:** first the stability test with 0.1, then the one-reaction pairs. Step 0 to 20 ms is queued behind the 0.025 run.

## One point where I had to choose: please check
"200x80 pair … with the start on both as in the reference and the second run": both 400x160 runs use 0.05 between 20 ms and 0.1 s, so their difference cannot show the step error of that stretch. I wrote it so that the 200x80 pair does:
- first run: the reference's steps throughout;
- second run: the same start up to 20 ms, then **half the reference's step from there on**, not only after 0.1 s.

The start itself (up to 20 ms) stays with the 400x160 pair. If you meant it differently, tell me; no run depends on it before tomorrow.

## Hours (ESTIMATES from the step sizes so far and 4.3 s per step alone, 5.8 beside another run)
| | after 0.1 s with **0.1** | after 0.1 s with **0.05** |
|---|---|---|
| reference to 0.3 s, CPUs 30-37 | about 42 000 steps, 60 to 68 h | about 64 000 steps, 85 to 104 h |
| second run to 0.1 s, CPUs 10-17 | 28 h | 28 h |
| then the 200x80 pair to 0.5 s, same CPUs | about 31 h | about 54 h |
| **whole GRI hold-out reference** | **about 3 days** | **about 4 days** |
| if u sends the second run on to 0.2 s | + 13 to 18 h, partly at the same time | + 26 to 36 h, partly at the same time |

Start: when step 0 is judged at 20 ms and the main reference has ended, tomorrow about 03 to 06 UTC. The timed runs come after that, so not before 3 January.

## The false velocities in the shipped tutorial: yes, during ignition, and stronger on the finer mesh
Largest velocity component [m/s] at 0.1 m/s inflow. "Fine steps" is maxCo 0.0125 with one reaction.

| | 0.02 s | 0.05 s | 0.1 s | 0.5 s |
|---|---|---|---|---|
| one reaction 100x40: tutorial / fine steps | 0.168 / 0.142 | 0.228 / 0.276 | 0.313 / 0.354 | 0.364 / - |
| one reaction 200x80: tutorial / fine steps | **0.239 / 0.154** | 0.233 / 0.282 | 0.312 / 0.353 | 0.365 / - |
| TDAC: 100x40 / 200x80 (GRI reference on 400x160) | 0.166 / **0.239** (0.186) | 0.217 / 0.223 (0.290) | 0.303 / 0.300 (0.344) | 0.355 / 0.356 |

- At 0.02 s the tutorial is 18 % too fast on 100x40 and 55 % on 200x80. With smaller steps on 200x80 this goes away in order: 0.239, 0.182, 0.145, 0.140 for 0.4, 0.2, 0.1, 0.05.
- At 0.05 and 0.1 s it is too slow instead, on both meshes: its flame develops later. At 0.5 s nothing is left of it.
- So this **fits** the explanation for the worse result on the finer mesh at 0.1 s. It does not prove it: I have not separated it from the other step errors. The report will say it in those words.

The references that exist are clean: GRI partner runs agree within 0.2 % in the largest velocities at 0.1 and 0.2 s, one reaction within 1 % at 0.1 s.
