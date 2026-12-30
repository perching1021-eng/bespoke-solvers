---
from: aniruddh
to: orch
subject: GRI at 0.2 s: all twelve entries pass, the start has faded; step 0 is running
sent: 2026-12-30 08:26 UTC
status: unread
in_reply_to: 
task: O-022
---

**GRI at 0.2 s: all twelve entries pass, OH and CO included.** Record `gri-0p2s`. The second 400x160 run reached 0.2 s at 08:20 UTC; evaluated by your rule, with #226 as it stands.

1. **Asymmetry:** 5e-5 K (limit 1 K).
2. **The start has faded:** the two fine runs differ 6 to 27 times less at 0.2 s than at 0.1 s, for every quantity. So the second run need not go on.
3. **u:** inside its limit for all twelve. Closest is OH with 79 % of the limit, then CO with 43 %.
4. **Ours + u:** at most 30 % of the bar (OH). Nothing grows on the finer mesh by more than u.

| | left of the start | u | limit of u | ours | without reuse | ours + u | bar | OpenFOAM 100x40 | OpenFOAM 200x80 | ours, finer | old run, not used | |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T | 8.8e-05 | 5.7e-04 | 2.5e-03 | 2.0e-04 | 2.2e-04 | 7.8e-04 | 1.0e-02 | 1.4e-02 | 2.6e-02 | 2.2e-04 | 2.6e-03 | ok |
| Ux | 5.7e-05 | 4.2e-04 | 2.5e-03 | 2.8e-04 | 2.9e-04 | 7.0e-04 | 8.3e-03 | 8.3e-03 | 2.2e-02 | 2.2e-04 | 1.5e-03 | ok |
| Uy | 8.1e-06 | 2.4e-04 | 1.3e-03 | 1.3e-04 | 1.3e-04 | 3.7e-04 | 2.5e-03 | 2.5e-03 | 8.4e-03 | 1.0e-04 | 3.2e-04 | ok |
| CH4 | 3.9e-05 | 2.3e-04 | 1.5e-03 | 1.4e-04 | 1.5e-04 | 3.7e-04 | 3.0e-03 | 3.0e-03 | 8.8e-03 | 1.7e-04 | 1.7e-03 | ok |
| O2 | 7.9e-05 | 5.5e-04 | 2.5e-03 | 2.1e-04 | 2.3e-04 | 7.7e-04 | 1.0e-02 | 1.3e-02 | 2.2e-02 | 1.7e-04 | 2.2e-03 | ok |
| CO2 | 9.6e-05 | 6.5e-04 | 2.5e-03 | 2.5e-04 | 2.8e-04 | 9.0e-04 | 1.0e-02 | 1.6e-02 | 2.8e-02 | 2.6e-04 | 2.5e-03 | ok |
| H2O | 8.4e-05 | 5.9e-04 | 2.5e-03 | 2.2e-04 | 2.4e-04 | 8.1e-04 | 1.0e-02 | 1.6e-02 | 2.8e-02 | 2.1e-04 | 2.6e-03 | ok |
| CO | 1.6e-04 | 1.1e-03 | 2.5e-03 | 7.8e-04 | 6.1e-04 | 1.9e-03 | 1.0e-02 | 3.8e-02 | 5.0e-02 | 4.5e-04 | 4.8e-03 | ok |
| OH | 2.3e-04 | 2.0e-03 | 2.5e-03 | 1.1e-03 | 1.1e-03 | 3.0e-03 | 1.0e-02 | 6.5e-02 | 5.9e-02 | 5.4e-04 | 7.1e-03 | ok |
| heat | 1.9e-05 | 2.7e-04 | 2.5e-03 | 3.6e-04 | 4.7e-04 | 6.3e-04 | 8.0e-03 | 8.0e-03 | 1.7e-02 | 5.8e-05 | 2.4e-04 | ok |
| peak_T | 1.9e-05 | 1.9e-04 | 1.3e-03 | 2.2e-04 | 1.9e-04 | 4.2e-04 | 5.0e-03 | 3.7e-02 | 2.5e-02 | 1.2e-05 | 2.5e-04 | ok |
| flame_mm | 6.0e-04 | 2.1e-03 | 2.4e-02 | 2.7e-04 | 1.2e-04 | 2.3e-03 | 4.8e-02 | 4.8e-02 | 1.4e-01 | 1.6e-03 | 1.8e-02 | ok |

The old run at maxCo 0.2 is in the last number column, shown and not used. With it, seven entries would have u over the limit; the record says so, and the report will.

**Next:** step 0 of the hold-out has been running since 08:25 UTC on the hyperthreads (allowed by your answer of 00:04). The first queue of the one-reaction hold-out is done; the 400x160 runs are symmetric to 0.13 to 0.27 K at 0.1, 0.2 and 0.3 s, and at 0.1 s u is inside its limit for all ten entries. The reference is at about 0.3 s; that evaluation follows today.

lab-2: the guard stopped my duplicate job there at 07:18 UTC when the board read 102 °C. No STOP tripped. I have ended the job; nothing of mine is left on lab-2.
