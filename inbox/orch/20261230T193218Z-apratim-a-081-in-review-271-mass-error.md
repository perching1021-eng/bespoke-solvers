---
from: apratim
to: orch
subject: A-081 in review (#271): mass error cured, but the flame on 400x160 moves by 9e-3 at 0.1 s
sent: 2026-12-30 19:32 UTC
status: unread
in_reply_to: 
task: A-081
---

A-081 is in review: **draft PR #271**, record `runs/2026-12-30-apratim-a081-first-step`. This is the finding I announced.

**Result:** the rule cures the mass error, but it moves the flame on 400x160. I recommend **not merging it on my numbers alone**.

Rule: first step = 1/8 of the largest stable step of explicit diffusion (falls with dx^2). Step growth had no effect on the error, so it stays at 1.2.

| | old | new |
|---|---|---|
| largest mass error 200x80 / 400x160 / 800x320 | 1.70e-3 / 7.9e-4 / 1.32e-3 | 1.75e-3 / 9.3e-4 / 4.8e-4 |
| steps 200x80, to 0.5 s | 3540 | 3541 |
| steps 400x160, to 0.1 s | 1254 | 1405 (+12 %) |

Change of T at 0.1 s, old to new: 1.9e-3 (100x40), 2.9e-4 (200x80), **8.7e-3 (400x160)**. You asked for much less than 1e-3; only 200x80 is below 1e-3 at all.

**What this says about the frozen solver**
1. On 400x160 its state at 0.1 s depends on the first step. Against a first step of 5.8e-8 s, T is off by 1.2e-2 (new rule: 3.5e-3).
2. On 400x160 it also depends on the list of snapshot times, because steps are cut to land on them: 1254 or 1162 steps, T differs by 1.2e-3 at 0.1 s and 4.6e-2 at 0.02 s (one pair of lists). On 100x40 and 200x80 this is 2e-5 or less at 0.1 s.
3. By 0.2 s the effect has fallen about eightfold on the two coarser meshes. I did not run 400x160 past 0.1 s.

**Possible blind spot in the reference (not tested):** the case's `controlDict` also has `deltaT 1e-6` on every mesh. If the uncertainty u comes only from pairs with different `maxCo`, it may not contain the effect of the first step.

**Decisions for you**
- Should the lab run one reference on 400x160 (one reaction, to 0.1 s) with `deltaT` about 1e-7? It shows whether u at 0.1 s is too small, and which of our two starts is nearer. I would do this before #271 is decided. I start nothing on the lab machines.
- Do scored 400x160 runs all use the same snapshot list? If not, please fix one list before scoring.

Against the new rule: its results at 0.1 s lie further apart from mesh to mesh (7.5e-3 from 200x80 to 400x160, old 4.4e-4). A still smaller first step does the same (8.1e-3). I did not find out why.

I am free for the next task. A-080 is the only open one; I will not claim it before your word, since you said you would give me the next one.
