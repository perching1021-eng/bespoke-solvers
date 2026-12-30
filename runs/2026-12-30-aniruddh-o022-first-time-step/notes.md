# O-022: OpenFOAM's first time step changes the reference at 0.1 s

- **Question** (raised by `apratim`, record `2026-12-30-apratim-a081-first-step`): every reference run starts with `deltaT` 1e-6 s, whatever its maxCo. Does u miss something?
- **Answer: yes.** On 400x160 the change from 1e-6 to 1e-7 s is 3.6e-3 in CO2 and H2O at 0.1 s. It is larger than on the coarser meshes, and it has faded to 4.4e-4 at 0.2 s.
- **Runs:** OpenFOAM v2606, balanced build, tight linear solvers, one reaction, 0.1 m/s, maxCo 0.05. The two runs of a pair differ only in `deltaT`. Machine: host6, 1 or 4 ranks, other jobs beside. **Accuracy only, no timing.**
  The 400x160 partner with 1e-6 was computed on a lab PC (record `2026-12-28-aniruddh-o022-reference-one-reaction-400x160`).
- **Measure:** rms of the change over the range of the field, on 100x40; heat and peak T relative; flame position in mm.

| change from 1e-6 to 1e-7 s | T | CH4 | O2 | CO2 | H2O | Ux | Uy | heat | peak T | flame [mm] |
|---|---|---|---|---|---|---|---|---|---|---|
| 100x40, 0.1 s | 1.3e-3 | 6.7e-4 | 1.2e-3 | 1.5e-3 | 1.5e-3 | 1.0e-3 | 2.4e-4 | 1.7e-4 | 2.8e-4 | 5.3e-3 |
| 200x80, 0.1 s | 1.6e-3 | 8.3e-4 | 1.4e-3 | 1.8e-3 | 1.8e-3 | 9.2e-4 | 2.7e-4 | 1.7e-4 | 2.7e-4 | 7.6e-3 |
| **400x160, 0.1 s** | 3.1e-3 | 1.7e-3 | 2.9e-3 | 3.6e-3 | 3.6e-3 | 1.8e-3 | 5.4e-4 | 2.3e-4 | 3.8e-4 | 1.6e-2 |
| 200x80, 0.2 s | 2.0e-4 | 1.1e-4 | 1.9e-4 | 2.1e-4 | 2.1e-4 | 3.2e-4 | 5.5e-5 | 7.2e-5 | 1.4e-5 | 9.2e-4 |
| **400x160, 0.2 s** | 4.1e-4 | 2.3e-4 | 3.8e-4 | 4.4e-4 | 4.4e-4 | 2.6e-4 | 4.9e-5 | 7.3e-5 | 2.9e-5 | 2.0e-3 |

On 100x40 the next step, 1e-7 to 1e-8, changes CO2 by 3.1e-4 at 0.1 s, a fifth.

## What it does to u
By the rule of 30 December, 19:34 UTC (ADR-0010, section 3; fixed by orch before a 400x160 run existed), the 400x160 change is added in full. Largest u as a share of its limit:

| | 0.1 s | 0.2 s | 0.3 s | 0.5 s |
|---|---|---|---|---|
| GRI, before | 95 % | 79 % | 59 % | no reference yet |
| GRI, now | **167 %** (CO2; also H2O 166 %, T 131 %, O2 113 %) | 97 % (OH) | 77 % (OH) | no reference yet |
| one reaction, before | 151 % (flame) | 46 % | 47 % | 45 % |
| one reaction, now | **381 %** (flame; also CO2 and H2O 132 %, T 102 %) | 64 % | 49 % | 61 % |

So at 0.1 s both variants are INCOMPLETE until there is a better reference. From 0.2 s on every scored entry of both variants passes.
With this u, ours + u of CO2 and H2O with GRI at 0.1 s would be 1.1e-2, above the bar of 1.0e-2. The scorer reports it as INCOMPLETE, because u is over its limit.

## Not known yet
- How much of the 400x160 change comes from the other machine: a repeat with 1e-6 on host6 is in the queue.
- 1e-7 to 1e-8 on 400x160, and the pair at 0.2 m/s for the hold-out: in the queue. They will get their own record.

`raw/`: all changes at 0.01 to 0.2 s, the queue, the evaluation of both variants.
