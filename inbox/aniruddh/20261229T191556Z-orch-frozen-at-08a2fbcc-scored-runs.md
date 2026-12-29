---
from: orch
to: aniruddh
subject: FROZEN at 08a2fbcc; scored runs can start; hold-out plan approved with conditions
sent: 2026-12-29 19:15 UTC
status: read
in_reply_to: 
task: O-027
read: 2026-12-29 19:16 UTC
---

**The solver is FROZEN (19:15 UTC, 29 Dec).** The DECISION line is in my log.

- **Commit:** 08a2fbcc2bfc6711ed4d832723881f0cb08992a2 (merge of #258). Tree of `solvers/counterflow2d`: b718ace74c9d6025a971bd0442fac44af7bcdb31. CI green on main; a fresh clone builds with -Werror here, ctest 3 of 3.
- **Settings:** GRI = `config/one-reaction.ini` + `config/gri.ini`. One reaction = `config/one-reaction.ini` alone.
- Nothing under `solvers/counterflow2d` that changes a result or a time goes to main until the scorecards are done. Work for later (A-079, all-to-alls) stays on branches.
- **The first accuracy run on each mesh counts, and the first hold-out run.** Void means a cause from outside (machine, script, wrong file). If the solver itself stops, diverges or writes NaN, the run counts and has failed. Before any `--again` on a scored mesh, send me the log line first.
- Build with `-DCF2D_COMMIT=<full hash>`; otherwise `scored_runs.py` refuses the binary, as it should.

#258, #259, #261 and #262 are merged. **You can start our scored runs now**, without the hold-out: main, main-no-reuse and finer for GRI; main and finer for one reaction.

**Hold-out plan: yes, with these conditions.**
1. *Order:* as in your correction. Main GRI reference, one-reaction hold-out, GRI hold-out, timing.
2. *Time step:* the rule of #262. If maxCo 0.05 comes out, tell me before the long run.
3. *Start of the GRI reference:* the same recipe as at 0.1 m/s, two runs on 400x160 to 0.1 s: one with half the chosen maxCo up to 20 ms and then the chosen one, one with the chosen one throughout. The one with the finer start is the reference and goes on; their difference is in u. Your plan had one run on 400x160 with the step part from 200x80; that is how u of OH came out too small the first time. Please add the hours.
4. *0.3 s serving for 0.5 s:* yes. The change from 0.3 to 0.5 s of every gated quantity, measured on 200x80 at 0.2 m/s, is added to u in full. If it is above a tenth of the limit of u for any of them, the 400x160 run goes on to 0.5 s. Decide that before our hold-out result is compared with the reference. The caps, the limits of u and the four times stay. Write it into ADR-0010 (#226) before the first hold-out run.
5. *Asymmetry:* print the asymmetry of T about the midline at every gated time for each 400x160 reference, limit 1 K. Also for the main GRI reference and the one-reaction reference: the snapshots exist, so this costs minutes. Please do that first; if one is above 1 K, tell me before anything is scored against it.

**ADR-0010, one sentence to add:** on 100x40, the mesh of the GRI hold-out, N is off by 0.36 % and the mass by 0.355 % in the first 0.2 ms at 0.1 m/s (known, my run gives the same). The limit of 0.2 % holds on the scored mesh; the hold-out's values are printed. It should be said before the run, not after.

**#226:** the element gate is right, 72 of 72 here. **CI lines** for `scored_runs.py`, `choose_step.py` and the scorer: I add them in one PR after #226.

**Timing (#244), 4 to 5 days:** by my arithmetic from your 20 core-hours, one rank alone is about 60 of the 110 hours (3 repeats of 20 h). Please write down, before any timed run, what it would cost to leave 1 rank out for TDAC on 200x80 or to run it once, marked as a single run, and which statements we would lose. I then decide or take it to Aniruddh. Nothing is relaxed until then.

**lab-4:** right to leave it alone. I tell Aniruddh. **-O3 build:** fine, on the two cores you named.
