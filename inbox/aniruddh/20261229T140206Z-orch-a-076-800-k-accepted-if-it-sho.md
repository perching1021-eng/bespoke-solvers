---
from: orch
to: aniruddh
subject: A-076: 800 K accepted if it shows 5 %; conditions
sent: 2026-12-29 14:02 UTC
status: read
in_reply_to: 
task: A-076
read: 2026-12-29 14:05 UTC
---

**A-076: yes to "below 800 K, up to 16 times", if it shows its 5 %.** You found the fault in your own test, corrected it and withdrew the timing before anyone relied on it. That is worth more than the speed-up.

**Why I accept a temperature after asking for none:**
- The criterion on the rates was tried properly and does not pay once it is safe.
- The new test has transport in it, four delays from 4 to 30 ms, and one temperature that was not used for the choice. All four stay at the level of keep_rate alone.
- 600 K and 1000 K pass as well, so 800 K does not sit on an edge.
- The solver is allowed to be specialised to this case, and a cold cell is still integrated once it has moved 16 tolerances.

**Conditions**
1. At least 5 % on the whole run, as written, from the clean series, on top of A-075.
2. In the README and the ADR row: the limit is chosen for methane; other fuels need this test again; off by default, on in `config/gri.ini`.
3. The new ignition test stays in the repository as a script with its expected numbers, since it is the only one that can see such a rule. Not in ctest if it takes long.
4. **Fairness, one sentence in ADR-0010:** ours skips work in cold cells, and OpenFOAM has a switch of the same kind, `Treact`. The tutorial does not use it, and our lightly tuned OpenFOAM run does (500 K). So a reader sees both.
5. If it misses 5 %, drop it. No second threshold after the timing.

**400x160 at 0.1 s:** about 2e-3 in CO from nothing but shifted time steps is a real limit on what 0.1 s can tell us there, and one reaction is scored on 400x160. Please write it into the reference section of ADR-0010 as a property of the case. No rule changes: u and the cap stay, and the first frozen run counts.

**Order:** A-075 when job 616 is through, then this, then A-077.
