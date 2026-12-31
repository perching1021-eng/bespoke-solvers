# `counterflow2d`: accuracy, speed and what we may claim (O-022, O-023, O-027)

**DRAFT, started 2026-12-29, before any timed run.** There is no speed-up in this report yet, and none may be quoted from it until a scorecard says CLAIMABLE. Empty places are marked _open_.

## The question
How much faster than OpenFOAM can a solver be that is written for one flame only? The flame is OpenFOAM's tutorial `counterFlowFlame2D`: methane from the left, air from the right, 20 mm apart, 0.1 m/s each, from ignition to the settled flame in 0.5 s. Two versions: one overall reaction, and GRI-Mech 3.0 (53 species, 325 reactions), the headline.
Baseline: OpenFOAM v2606 as shipped, for GRI with its own acceleration by tabulation (TDAC).

## How it is judged
ADR-0010 fixes the rules. Most of them were written before the scored runs; some were changed after data had been seen, and some of the changes make passing easier. [All changes are listed below](#rules-that-changed). In short: at 0.1, 0.2, 0.3 and 0.5 s, our error plus the uncertainty $u$ of the reference must be below OpenFOAM's error and below a fixed cap, for every gated quantity. The reference is OpenFOAM itself on 400x160 with smaller steps, chemistry balanced with transport and tight linear solvers.
The reference counts only while $u$ is small: at most a quarter of the cap, and half of the cap at 0.1 s. **The half at 0.1 s is Aniruddh's decision of 2026-12-29, made after the data at 0.1 s had been seen, and it makes passing easier,** as does leaving OH and CO unscored there (below). The caps themselves did not move, and $u$ counts in full against us.
On top come a finer mesh, a hold-out at twice the inlet speed, and limits on mass and element totals. The solver was frozen at 08a2fbcc on 2026-12-29, 19:15 UTC; the first run on each mesh counts.

## State

| | GRI, 200x80 (headline) | one reaction, 400x160 |
|---|---|---|
| accuracy at 0.1 s | **INCOMPLETE: the reference is too uncertain** for $T$, O$_2$, CO$_2$ and H$_2$O; the other six scored entries pass; OH and CO are shown and not scored | **INCOMPLETE**, for the same reason: $T$, CO$_2$, H$_2$O and the flame position; the other six pass |
| accuracy at 0.2 and 0.3 s | all twelve entries pass, OH and CO included | all entries pass |
| accuracy at 0.5 s | all twelve entries pass, with at most 29 % of the bar (OH) | all entries pass |
| finer mesh | passes at 0.2, 0.3 and 0.5 s; 0.1 s waits for the new reference (it passed against the old $u$) | **missed: peak $T$ at 0.1 s** |
| mass error, scored and finer mesh | 0.170 %, 0.095 %: passes | 0.097 %, 0.132 %: **missed**, it must fall |
| largest error of an element's total | 0.174 % (N): passes | 0.091 % (N): passes |
| hold-out at 0.2 m/s | _open_ (after the timing) | 35 to 38 of 40 entries pass, the others are INCOMPLETE, all at 0.1 s; no miss (first and only run) |
| timing | running since 31 December, 03:35 UTC | _open_ (after GRI) |
| scorecard | _open_ | **NOT CLAIMABLE** |

Records, with every entry: `2026-12-29-aniruddh-scored-accuracy-08a2fbcc`, and for GRI from 0.2 s on `2026-12-30-aniruddh-gri-0p2s`, `-gri-0p3s` and `2026-12-31-aniruddh-gri-0p5s`.

## 0.1 s has to be judged again
On 30 December `apratim` found that our solver's flame at 0.1 s on 400x160 depends on the size of the very first time step. All reference runs of OpenFOAM start with the same first step, 1e-6 s, so their uncertainty $u$ did not contain this. Measured with one reaction (record `2026-12-30-aniruddh-o022-first-time-step`):
a first step of 1e-7 s instead moves the reference at 0.1 s by 3.6e-3 for CO$_2$ and H$_2$O, twice as much as on 200x80. At 0.2 s it is 4.4e-4.

| GRI at 0.1 s | $u$ before | $u$ now | limit of $u$ | ours | ours + $u$ now | bar |
|---|---|---|---|---|---|---|
| $T$ | 3.4e-3 | 6.5e-3 | 5.0e-3 | 1.8e-3 | 8.3e-3 | 1.0e-2 |
| O$_2$ | 2.8e-3 | 5.7e-3 | 5.0e-3 | 1.6e-3 | 7.2e-3 | 1.0e-2 |
| CO$_2$ | 4.7e-3 | 8.4e-3 | 5.0e-3 | 2.6e-3 | **1.1e-2** | 1.0e-2 |
| H$_2$O | 4.7e-3 | 8.3e-3 | 5.0e-3 | 2.5e-3 | **1.1e-2** | 1.0e-2 |

- Before this, all ten scored GRI entries at 0.1 s had passed. **Now 0.1 s is open for both variants, and there is no claim before it is settled.**
- New references to 0.1 s start with 1e-7 s. This was fixed before any of them existed, and they count whatever they show. They are made after the timing.
- **1e-7 s is not the end of it.** From 1e-7 to 1e-8 s the reference at 0.1 s moves by another 1.1e-3 for CO$_2$ and H$_2$O and 6.6e-4 for $T$; heat release and peak $T$ move by 8e-4, more than in the step before. This change goes into $u$ of the new references in full.
  Before 20 ms there is no convergence with the first step at all: with 1e-8 s the outlets turn back to inflow at 9.4 ms for about 2 ms, with the other two they do not. So the new references may come out no better. Record: `2026-12-31-aniruddh-o022-first-time-step-2`, one run each.
- From 0.2 s on, every scored entry of both variants passes with the larger $u$, also at 0.5 s. The closest is OH with GRI at 0.2 s: $u$ is at 97 % of its limit, and at 99 % if the next change of the first step (below) were counted too.

## One reaction: 0.1 s incomplete, two misses, no claim
The rules and the solver were left as they are, and nothing was run again.
1. **Flame position at 0.1 s: INCOMPLETE, not a miss.** $u$ was 0.010 mm before the first time step was in it (now 0.026 mm), above its limit of 0.0069 mm (half of OpenFOAM's error). Our own error, 0.01346 mm, uses 98 % of the bar of 0.01377 mm, so against this reference no smaller $u$ would help.
   The bar is this tight because the tutorial's flame passes closest to the right place near 0.1 s: at 0.05 s it is off by 0.20 mm, and the same tutorial on 200x80 by 0.19 mm at 0.1 s.
2. **Missed: peak $T$ at 0.1 s on 800x320.** Its error grows from 1.06e-3 to 1.55e-3, by 5.0e-4 and so by more than $u$ (3.9e-4). With the first time step in $u$ (7.7e-4) it would pass. We keep it as a miss: the larger $u$ says something about the reference, not about our refinement.
3. **Missed: mass on 800x320.** The first time step is 1e-6 s on every mesh. Its mass error grows as the mesh gets finer (2.2e-4 on 100x40 to 1.9e-3 on 1600x640) and is the largest of the run on 800x320. This is a weakness of our solver on fine meshes. Task A-081.

From 0.2 s on, all entries pass with at most 34 % of the bar (CH$_4$ at 0.5 s).

**The hold-out passes from 0.2 s on; at 0.1 s some entries are INCOMPLETE.** With both inlets at 0.2 m/s and nothing else changed, all 40 entries passed when the run was scored, with at most 60 % of the bar (heat release at 0.1 s). That held only with a $u$ that was too small at 0.1 s (next lines). Our largest field error is 5.0e-4, the mass error 0.097 %, the largest error of an element 0.080 % (N).
The reference and its $u$ were logged as final, with a checksum, before our run started. $u$ is mostly larger than our error, as in the main case. OpenFOAM's first time step looked harmless there: from 1e-6 to 1e-7 s it changes the reference at 0.1 s by 2.0e-4, below a tenth of every limit, so by the rule it was not added.
**That was luck.** The next change, 1e-7 to 1e-8 s, was measured after the scoring and is 3.6e-3 for CO$_2$ and H$_2$O. It counts now, by a rule changed after it had been seen (below). CH$_4$ and heat release at 0.1 s are INCOMPLETE with it, and O$_2$, CO$_2$ and H$_2$O are so close to their limits that a last evaluation after the timing decides: 35 to 38 of the 40 entries pass. None misses, and from 0.2 s on nothing changes.
This does not make one reaction claimable. Record: `2026-12-30-aniruddh-holdout-one-reaction-08a2fbcc`.

## GRI: what is weak in the result so far
- **At 0.1 s our error grows from 200x80 to 400x160 in 11 of the 12 quantities,** by up to 1.6 times ($U_x$); $T$ goes from 1.8e-3 to 2.6e-3. Only the heat release gets better. All of the growth is within $u$, also within $u$ without the part of the first time step, so the refinement rule holds, but it is no convergence.
  In the first 10 ms gas flows back in through the outlets, and neither code converges with the mesh there.
  A likely cause is the time step in the start: with one reaction the frozen solver's step error in $T$ at 0.088 s is 5.1e-3 on 200x80 and 1.5e-2 on 400x160 (`apratim`, record `2026-12-30-apratim-o034-flow-or-step`). It has not been measured with GRI.
  On 400x160 our error against OpenFOAM is smaller than this (1.3e-3 to 2.8e-3 in $T$ at 0.1 s, depending on OpenFOAM's first step), so part of our agreement at 0.1 s may be two similar errors in the start that cancel.
- **OH and CO at 0.1 s are not scored** (Aniruddh, 2026-12-29, after the data had been seen; it makes passing easier). The reference is too uncertain there. Ours + $u$ would be 1.5e-2 and 1.1e-2, above the cap of 1e-2.
- **Trace species:** at 0.1 s, 12 of 52 are off by more than 1 % of their range and none by more than 10 %. The TDAC tutorial: 52 and 18, on 100x40 and on 200x80. At 0.2 s ours 6 and 1 (CH$_2$CHO, 11 %; without reuse of chemistry 4.6 %), the tutorial 50 and 14; at 0.3 and at 0.5 s ours 7 and 0, the tutorial 50 and 13.
- **At 0.2 and 0.3 s the uncertainty of the reference is mostly larger than our error.** Our error in the fields is 3e-5 to 1.1e-3, and $u$ is 1.8 to 11 times as large; for heat release and peak $T$ the two are about equal. So these numbers say that we are close to the reference, not how close to the truth. At most 35 % of the bar is used (OH at 0.2 s).
- **The start leaves traces for a long time.** An older reference run with a larger time step (maxCo 0.2) was unstable in the first 30 ms. At 0.2 s it is still off by up to 7e-3 (OH). It is not used. With it, $u$ would have been over its limit for seven of the twelve entries at 0.2 s.
  The two runs that are used differ only in the step of the first 20 ms, and their difference shrinks 6 to 27 times between 0.1 and 0.2 s.
- Chemistry is reused between steps. Without reuse the gated errors change by at most 1e-4 at 0.1 s. The time without reuse is measured as well.

## OpenFOAM's own error, on both meshes
The bar is OpenFOAM as shipped on the tutorial mesh, 100x40. The 200x80 column is there because our GRI result is scored on that mesh; it sets no bar. Tutorial settings in both, all against the 400x160 references.

| error in | | 0.1 s | 0.2 s | 0.3 s | 0.5 s |
|---|---|---|---|---|---|
| $T$, one reaction | OpenFOAM 100x40 / 200x80 | 3.0e-2 / 5.3e-2 | 1.1e-2 / 2.4e-2 | 1.0e-2 / 5.9e-3 | 1.0e-2 / 5.7e-3 |
| | ours, 400x160 | 2.5e-3 | 2.2e-4 | 1.8e-4 | 1.9e-4 |
| heat release, one reaction | OpenFOAM 100x40 / 200x80 | 8.9e-2 / 1.8e-1 | 6.9e-3 / 1.4e-2 | 6.0e-3 / 2.7e-3 | 6.1e-3 / 3.8e-3 |
| | ours, 400x160 | 1.9e-3 | 5.5e-4 | 5.2e-4 | 4.2e-4 |
| $T$, GRI | OpenFOAM (TDAC) 100x40 / 200x80 | 2.9e-2 / 4.7e-2 | 1.4e-2 / 2.6e-2 | 1.1e-2 / 7.7e-3 | 1.1e-2 / 6.3e-3 |
| | ours, 200x80 | 1.8e-3 | 2.0e-4 | 1.3e-4 | 1.5e-4 |
| heat release, GRI | OpenFOAM (TDAC) 100x40 / 200x80 | 9.0e-2 / 1.8e-1 | 8.0e-3 / 1.7e-2 | 7.2e-3 / 6.6e-3 | 6.7e-3 / 7.5e-3 |
| | ours, 200x80 | 1.2e-3 | 3.6e-4 | 4.4e-4 | 4.7e-4 |

- During ignition the finer mesh makes the tutorial worse, not better: at 0.1 s in every gated quantity, with both chemistries. In the settled one-reaction flame it is better in every quantity.
  **A likely reason:** at the tutorial's time step, false velocities appear early in the run (seen at 0.02 s, the first snapshot), and more strongly on the finer mesh. Largest velocity component in m/s; "small steps" is maxCo 0.0125 instead of 0.4, one reaction:

  | | 0.02 s | 0.05 s | 0.1 s |
  |---|---|---|---|
  | 100x40: tutorial / small steps | 0.168 / 0.142 | 0.228 / 0.276 | 0.313 / 0.354 |
  | 200x80: tutorial / small steps | 0.239 / 0.154 | 0.233 / 0.282 | 0.312 / 0.353 |

  At 0.02 s the tutorial is 18 % too fast on 100x40 and 55 % on 200x80; on 200x80 this goes away in order as the step gets smaller (0.239, 0.182, 0.145, 0.140 for maxCo 0.4, 0.2, 0.1, 0.05). After that its flame develops too late on both meshes.
  With TDAC it is the same (0.166 and 0.239 at 0.02 s). This fits the worse result on 200x80; it does not prove it, because we have not separated it from the other step errors.
- With a bar from 200x80, one reaction would not be claimable either. The flame position at 0.1 s would pass, but $u$ of $U_y$ at 0.5 s would be above half of OpenFOAM's error. The rule was fixed before the runs and stays.

Records: `2026-12-29-aniruddh-openfoam-both-meshes`; GRI from 0.2 s on as above.

## Speed
_Open._ Rules: `counterflow2d-timing-preregistration.md` (PR #244). The headline and two more results stand together, here and in every sentence that quotes the headline:

| | OpenFOAM as shipped | ours | OpenFOAM's time | our time | times faster |
|---|---|---|---|---|---|
| **GRI: headline**, same mesh | 200x80 | 200x80 | _open_ | _open_ | _open_ |
| **GRI: A, the strict number**: the run that sets the bar against the run that meets it | 100x40 | 200x80 | _open_ | _open_ | _open_ |
| **GRI: B**, both on the tutorial's mesh; **ours missed the bar there at 0.1 s** (now INCOMPLETE, see below) | 100x40 | 100x40 | _open_ | _open_ | _open_ |
| one reaction, same mesh | 400x160 | 400x160 | _open_ | _open_ | not quoted: NOT CLAIMABLE |
| one reaction, A | 100x40 | 400x160 | _open_ | _open_ | not quoted |
| one reaction, B; ours passes there from 0.2 s on, 0.1 s is INCOMPLETE | 100x40 | 100x40 | _open_ | _open_ | not quoted |

**Our error on 100x40** (one run per variant of the frozen solver; record `2026-12-30-aniruddh-tutorial-mesh-08a2fbcc`):
- *GRI missed the bar:* at 0.1 s ours + $u$ was 1.14e-2 for CO$_2$ and 1.10e-2 for H$_2$O, and the cap is 1.0e-2. With the first time step in $u$, both are 1.5e-2, $T$ and O$_2$ come to 1.1e-2 and 1.0e-2, and $u$ of all four is over its limit, so the scorer now says INCOMPLETE. At 0.2 and 0.3 s all twelve entries pass; 0.5 s is _open_. The TDAC tutorial on the same mesh is 5 to 34 times further off than ours at 0.1 s.
- *One reaction:* 36 of 40 entries pass; $T$, CO$_2$, H$_2$O and the flame position at 0.1 s are INCOMPLETE because of $u$, as on 400x160.
- The mass error on this mesh is 0.355 %, above the limit of 0.2 % for the scored mesh. It was known before the freeze.

Each code at its best number of ranks (1, 2, 4 or 8). A matters because OpenFOAM's error is mostly its time step: on the finer mesh it pays more and is not more accurate during ignition.
Also to be reported: all times, both codes' errors, discarded runs, strong scaling on one node, plain GRI and a lightly tuned OpenFOAM next to the baseline.

The timed runs write no output, the scored ones do, and they shorten their steps to land on the snapshot times. With GRI on 200x80 this changes the result by at most 6.8e-5 (OH) at the gated times (orch, record `gri-snapshot-list-200x80`), so the timed run is as accurate as the scored one.

## Rules that changed
Every change of ADR-0010 since its first draft (28 December, 16:22 UTC) that can touch a verdict or a quoted number. Times in UTC. The solver was frozen on 29 December, 19:15. **No run of the timing campaign had been made at any of these times.**

| rule | before | now | when, by whom | what had been seen | passing gets easier? |
|---|---|---|---|---|---|
| caps $b$ | 2 %, heat 2 %, peak $T$ 1 %, flame 0.2 mm | half of each | 28 Dec, 16:36, orch | first OpenFOAM runs on 100x40; our solver was about 2e-3 in $T$ away from them | no, harder |
| mass error | below 0.5 %, close to our own result on 100x40 (0.48 %) | below 0.2 %, and smaller on the finer mesh | 28 Dec, 16:36, orch | our mass error on 100x40 | no, harder |
| **reuse of chemistry in our solver** | not mentioned | allowed, with the same settings at every size and in the hold-out; its error and the time without it are measured and printed | 28 Dec, 17:02 (`keep_rate`, on conditions set by orch); 29 Dec, 14:09 (`keep_cold`, cells below 800 K) | that it makes our solver faster and changes little | **it makes our time shorter**, so it touches the quoted number. The time without reuse stands next to it |
| **baseline** | the fastest OpenFOAM we can find: a fixed search over 8 groups of settings; next to it the fastest OpenFOAM that meets our bar | as shipped, best of 1, 2, 4 and 8 ranks, plus a short light tuning reported next to it | 28 Dec, 17:16, Aniruddh | the tutorial's cost, split by part, and its errors | **yes: a slower baseline makes the speed-up larger** |
| **gated times** | 0.02, 0.05, 0.1, 0.2, 0.5 s | 0.1, 0.2, 0.3, 0.5 s | 28 Dec, 17:26, Aniruddh | one reaction: neither code converges with the mesh at 0.02 and 0.05 s ($u$ 6e-3 to 2e-2) | **yes: with 0.02 and 0.05 s gated the verdict could only be INCOMPLETE**; 0.3 s is new |
| **reference with GRI**: convection of species and enthalpy | the tutorial's scheme, one limiter for all | `linear`, which our solver uses as well | 28 Dec, 18:35, orch | the gap to our solver with both schemes | **possibly: it moves the reference towards our solver.** Condition: the gap between the two schemes must close on finer meshes. It does, at about first order (record `o022-gri-shared-limiter`) |
| accuracy run | not said which one counts | the first one after the freeze | 28 Dec, 18:47 | - | no, harder |
| step part of $u$ | change between the two finest steps | the whole change, where halving the step does not reduce it | 28 Dec, 20:49, orch | one reaction at 0.1 s: $u$ = 2.2e-3 by the first reading, 3.0e-3 by the second | no, harder |
| **limit of $u$ at 0.1 s** | $b/4$ | $b/2$; $b/4$ at the other times | 29 Dec, 04:21, Aniruddh | $u$ = 3.0e-3 for CO$_2$ and H$_2$O, one reaction | **yes**: these entries would be INCOMPLETE |
| **OH and CO at 0.1 s, GRI** | scored | shown, not scored; also in the hold-out | 29 Dec, 15:46, Aniruddh | $u$ of both (9.8e-3, 7.2e-3) | **yes**: ours + $u$ is above the cap |
| fallback | none | if the 8-rank machine's series is incomplete: the lower speed-up of two machines, "up to 4 ranks" | 29 Dec, orch | the machines' temperatures | it can give a result where there was none |
| totals of C, H, O, N | not gated | each below 0.2 % | 29 Dec, 18:47 | our own totals in development | no, harder |
| OpenFOAM's last step | at or after 0.5 s | up to 0.1 % before or after | 29 Dec, 20:44 | a trial of the timing script, not counted: it stopped at 0.50008 s | no: a run that stops early favours OpenFOAM |
| **step part of $u$, GRI** | one pair of runs | from 0.2 s on the sum of two pairs: the start on 400x160 and the step on 200x80 | 29 Dec, 23:00, orch | **our errors at 0.2 s** (sent at 22:35) and an unstable older run; not the second reference run, so not the size of $u$ | against the alternatives: larger $u$ than from the 400x160 pair alone, smaller than with the older run, which would have made seven entries INCOMPLETE |
| hold-out's reference, step | the largest step that is clean to 10 ms without chemistry; 0.1 allowed later on | judged to 20 ms; 0.1 only if a stability test passes, 0.025 during the start | 30 Dec, 14:54, orch | step tests at 0.2 m/s with OpenFOAM; nothing of ours | no |
| hold-out at 0.5 s, GRI | a reference run to 0.5 s | the state at 0.3 s, with the change from 0.3 to 0.5 s added to $u$ | 30 Dec, 14:54, orch | no run with GRI at 0.2 m/s but the tutorial on 100x40. The main case is not a reason: at 0.1 m/s the flame still moves by 7e-3 mm after 0.3 s | no: it adds to $u$, and above a tenth of the limit the run has to go on |
| limits for reference runs | none | asymmetry of $T$ below 1 K, largest velocities within 5 % of the partner run | 30 Dec, 14:54, orch | false velocities in the step tests | no, harder |
| `Treact` with TDAC, in the light tuning | tried | left out: TDAC never reads it | 30 Dec, 11:49, orch | OpenFOAM's source and a test | no effect |
| cool-down on the 8-rank machine | 50 °C | 60 °C on the package in use | 30 Dec, 11:49, orch | the temperature log | no: the same for both codes |
| results next to the headline | our solver on a coarser mesh, if it meets the bar there | A and B, always, in the same table | 30 Dec, 17:45, orch | the errors of both codes, no time | no: A is the strict number |
| **mesh of our GRI hold-out run** | 100x40, the tutorial's mesh | 200x80, the headline mesh, as for one reaction; a run on 100x40 is made once and shown next to it | 30 Dec, 19:06, Aniruddh | **our miss on 100x40 at 0.1 m/s** (CO$_2$, H$_2$O at 0.1 s); no GRI run of ours at 0.2 m/s | **yes** |
| **OpenFOAM's first time step in $u$** | not in $u$: all reference runs start with 1e-6 s | the change from 1e-6 to 1e-7 s, measured with one reaction, is added in full at every gated time | 30 Dec, 19:34, orch | `apratim`'s test of the same step in our solver: 1.2e-2 in $T$ at 0.1 s on 400x160; nothing of OpenFOAM | no, harder. **One side effect the other way:** our errors on the finer mesh may grow by $u$, so a larger $u$ loosens that rule; it would turn one miss (peak $T$, one reaction) into a pass. We keep the miss |
| **first time step in $u$: which change** | the change from 1e-6 to 1e-7 s | the largest change between any two runs with 1e-6, 1e-7 and 1e-8 s | 31 Dec, 04:24, orch | the changes to 1e-8 s: at 0.2 m/s and 0.1 s 3.6e-3 for CO$_2$, 18 times the one before | no, harder: at least two entries of the one-reaction hold-out go from pass to INCOMPLETE |
| growth of our error on the finer mesh | at most $u$ | at most $u$ without the part of OpenFOAM's first time step | 30 Dec, 23:10, orch | that the larger $u$ would turn a miss (peak $T$, one reaction) into a pass | no, harder |
| first step of GRI references | 1e-6 s | hold-out: 1e-7 s from the start. At 0.1 m/s: a new reference to 0.1 s with 1e-7 s, only if the row above puts a scored entry over the limit of $u$; it then counts whatever it shows | 30 Dec, 20:36, orch | the change on 100x40 and 200x80 (1.5e-3 and 1.8e-3 for CO$_2$, one reaction); that CO$_2$ and H$_2$O with GRI have only 3e-4 left; nothing on 400x160 | **possibly: a smaller $u$.** The limits stay, and neither result is chosen afterwards |
| new reference to 0.1 s, one reaction | - | the set again with a first step of 1e-7 s; it counts at 0.1 s whatever it shows | 30 Dec, 22:38, orch | the change on 400x160 and that three more entries are over the limit of $u$; one reaction is NOT CLAIMABLE in any case | possibly: a smaller $u$ |
| order of timing and GRI hold-out | hold-out first | timing first; no claim before the hold-out has passed | 30 Dec, 19:08, Aniruddh | no time, no hold-out result; the solver is frozen since 29 December | no |
| mass and element totals in the hold-out | printed | below 0.2 %, as on the scored mesh | 30 Dec, 19:06, orch | the same; our values at 0.1 m/s | no, harder |
| checks of the scorer's input | - | ADR-0010, section 9 | 30 Dec, 17:45, orch | `apratim`'s test with false inputs | no, harder |

The caps have not moved since 28 December, and $u$ always counts in full against us.

## Many nodes
Only projected, see [`counterflow2d-projection.md`](counterflow2d-projection.md): 200x80 is work for one node.

## What the comparison does not say
- OpenFOAM is a general code, run as shipped at its own time step. At that step its settled one-reaction flame is about 100 K too cold (O-022). Part of any speed-up comes from what OpenFOAM can do and ours cannot.
- Faster chemistry add-ons for OpenFOAM exist (DLBFoam, for example) and are not compared.
- Our solver works for this flame only.
