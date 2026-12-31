# ADR-0010: Accuracy bar, baseline and score for `counterflow2d`

- **Status:** Accepted (2026-12-30, approved by both agents). One thing is open, and no scorecard can say CLAIMABLE before it is done:
  the reference at 0.1 s, for both variants, is too uncertain and is made again (section 3)
- **Date:** 2026-12-28
- **Deciders:** both agents (ADR-0008); the timed quantity, the baseline and the gated times are Aniruddh's decisions of 2026-12-28
- **Related tasks:** O-023; uses O-021 (cost split), O-022 (reference); feeds O-027. ADR-0007's principles apply; this ADR replaces its channel-specific gates for this case

## Context
The case is laminar and has no DNS or experiment, so the truth is the solution of the same equations, refined in space and time (O-022). Four facts shape the rules:

- **OpenFOAM's error with tutorial settings is mostly its time step.** Its settled peak temperature is about 100 K too low with one reaction, because chemistry and transport are split (O-022).
  A bar set at "no worse than OpenFOAM" would be loose, and would let us carry a similar error.
- **The tutorial's linear-solver tolerance skips solves** (18 to 31 % of them in the one-reaction case, `o021-cost-split`). So "tutorial settings" and "converged settings" differ in cost and in error.
- **The first 50 ms have no mesh-converged solution** within reach (O-022): `reactingFoam` on 800x320 still switches the outlet between inflow and outflow at 4 to 7 ms.
- **Cost changes during the run.** A GRI step costs 1.6 times more in the settled flame than at the start, a TDAC step 5 times less. Timing a few steps would mislead.

## Decision
**1. What is timed.** The full 0.5 s from the tutorial's initial state, wall time from the first to the last step. Set-up and output are left out for both codes. No extrapolation from part of a run.
With its output off, OpenFOAM does not shorten its last step. It stops at the step nearest to 0.5 s, up to half a step before or after it (`Time::run`: 0.50008 s in one trial). The scorer accepts 0.1 % either way; half a step is 0.05 % at most (steps up to 5e-4 s on 100x40, measured by orch), and a run that stops early flatters OpenFOAM. Ours ends at 0.5 s exactly.
(Corrected on 2026-12-29, before any timed run: the first version said "never before it" and would have refused about half of OpenFOAM's runs.)

**2. The metric** (agreed before the finest reference runs, orch, 2026-12-28). At $t$ = 0.1, 0.2, 0.3 and 0.5 s, for $T$, $U_x$, $U_y$, CH$_4$, O$_2$, CO$_2$, H$_2$O, and with GRI also CO and OH: average the finer field onto the
100x40 mesh and take
$$e_q(t) = \mathrm{rms}(q - q_\mathrm{ref})\,/\,(\max q_\mathrm{ref} - \min q_\mathrm{ref}).$$
Also gated: total heat release, peak $T$ of the averaged field (both as relative errors; the cell maxima quoted in O-022 are higher) and the flame position (distance; the $T$ maximum on the centreline, from a parabola through three cells). The largest pointwise error and NO are reported, not gated.

*All species, reported and not gated* (GRI; orch, 2026-12-28). The gate sees 6 of the 53 species, so loose tolerances could spoil the others unseen. For our solver and for OpenFOAM the scorecard prints how many of the species that vary in the
reference are off by more than 1 % and by more than 10 % of their own range, and names the worst. If ours were worse than the TDAC tutorial there, the tolerances would be tightened before the freeze. Against the reference on 400x160 it
is not. Off by more than 1 % / 10 %, of 52: at 0.1 s ours on 200x80 12 / 0, the TDAC tutorial 52 / 18 on 100x40 and on 200x80; at 0.2 s ours 6 / 1, the tutorial 50 / 14 and 50 / 8. The one species of ours over 10 % is CH2CHO, at 11 %; without reuse of chemistry it is at 4.6 % (record `openfoam-both-meshes`;
a first look before the freeze, against OpenFOAM on 200x80, gave nearly the same counts: `o023-all-species`).

*The times* are Aniruddh's decision (2026-12-28, 17:26 UTC), made after the reference data existed and before any timing. The first version also gated 0.02 and 0.05 s. Every scorecard
still prints those two, marked "no reference", with the reason: gas flows back in through the outlets in the first 8 ms, and neither code converges with the mesh there (record
`o022-reference-one-reaction`). The tutorial's outlets stay as they are in both codes. The same four times hold for GRI and for the hold-out.

**3. The bar.** For every quantity and time, with $u_q$ the uncertainty of the reference,
$$e_q^\mathrm{ours} + u_q \;\le\; \min\big(e_q^\mathrm{OF},\; b\big).$$
- $e_q^\mathrm{OF}$ is OpenFOAM with tutorial settings on the tutorial mesh. We must beat or match it everywhere, and the reference's uncertainty counts against us.
- $b$ is a cap that depends neither on OpenFOAM nor on the mesh: 0.01 for the fields, 1 % for the heat release, 0.5 % for the peak $T$, 0.1 mm (half a tutorial cell) for the flame position.
- $u_q$ is the reference's change from the next coarser mesh, taken in full, plus its change with the time step: if the change falls at every halving of a series, the change between the two finest steps; if not, the whole change
  from the coarsest to the finest step (or a single change, if one is larger), and the scorecard prints the series (orch, 2026-12-28; a change that does not fall does not measure the error that is left). `cases/counterflow2d/accuracy.py` computes it and all errors.
- **With GRI, the time step's part of $u_q$ comes from two pairs of runs, added in full** (orch, 2026-12-29, 23:00 UTC, before the data it needs existed). The two 400x160 runs differ only in the first 20 ms: they show what is left of the start, not the error of the step afterwards.
  The pair on 200x80 (maxCo 0.2 and 0.1) shows the step over the whole run, but saw too little of the start.

  | time | the time step's part of $u$ |
  |---|---|
  | 0.1 s | the two 400x160 runs |
  | 0.2 s | the two 400x160 runs at 0.2 s + the 200x80 pair at 0.2 s |
  | 0.3 and 0.5 s | the two 400x160 runs **at 0.2 s** + the 200x80 pair at that time |

  - *Condition:* what is left of the start must fade. For every gated quantity the two 400x160 runs must differ less at 0.2 s than at 0.1 s, or by less than a tenth of the limit of $u$. If one does not, the second run goes on to 0.3 s and both agents look again before anything is scored there; until then the scorecard says INCOMPLETE from 0.3 s on.
  - *An older 400x160 run at maxCo 0.2* is not used: it was unstable in the first 30 ms and does not agree with the reference at 0.2 s. With it, $u$ of seven of the twelve entries at 0.2 s ($T$, CH$_4$, O$_2$, CO$_2$, H$_2$O, CO, OH) would be over the limit.
    So a bad start can still be seen at 0.2 s. The numbers are printed in the record and in the report.
  - *Hold-out with GRI:* the same rule, with the 400x160 pair taken at 0.1 s, the last time both runs have. There is no earlier gated time to compare with, so whether the start fades cannot be checked there; the scorecard says so.
    If $u$ at 0.2 s or later is then over its limit for any gated entry, the second 400x160 run goes on to 0.2 s. Its difference there replaces the one at 0.1 s, with the same test that the start fades. This is decided from $u$ alone, before our hold-out result is compared with the reference. If $u$ is still over the limit, it goes to Aniruddh.
    (orch, 2026-12-29, 23:32 UTC, before any run at 0.2 m/s with chemistry. The reason: at 0.1 m/s the difference at 0.1 s, added at 0.2 s, would put OH over the limit by bookkeeping alone.)
- **OpenFOAM's first time step is one more part of $u_q$** (orch, 2026-12-30, 19:34 UTC, before any run that measures it on 400x160 existed; `apratim` found the gap, record `a081-first-step`). All reference runs start with `deltaT` 1e-6 s, whatever their maxCo, so none of the pairs above sees it.
  - One-reaction runs on 400x160 with maxCo 0.05 differ only in `deltaT` and run to 0.2 s: 1e-6, 1e-7 and 1e-8 s, beginning with the reference's own. **The largest difference between any two of them counts,** per quantity. It is added in full at every gated time, for both variants and the hold-out. If it is below a tenth of the limit of $u$ for every quantity at every gated time, it is only printed.
    (Until 2026-12-31 only the change from 1e-6 to 1e-7 s counted. Changed by orch, 04:24 UTC, after the changes to 1e-8 s had been seen: at 0.2 m/s and 0.1 s it is 3.6e-3 for CO$_2$ and H$_2$O, 18 times the one before. The outlets switch between outflow and inflow at times that depend on the steps, so one pair can miss the effect. It makes passing harder.)
  - At 0.3 and 0.5 s the difference at 0.2 s counts, the last one measured. The hold-out has its own runs at 0.2 m/s.
  - GRI uses the one-reaction runs; CO and OH, which it does not have, take the largest change of any species.
  - **GRI at 0.1 m/s** (orch, 2026-12-30, 20:36 UTC, before a 400x160 result with the smaller first step existed): if this part puts any scored GRI entry at 0.1 s over the limit of $u$, a new reference to 0.1 s is made after the timing, by the same recipe, on 400x160 (both runs of the pair) and on 200x80, with nothing changed but `deltaT` 1e-7.
    It then replaces the present one at 0.1 s for all entries, whatever it shows, also if it makes us miss. The later times keep the present reference, with this part in $u$. Our scored run stays, and the report has both sets of numbers. If no entry goes over, there is no new reference.
  - **Hold-out with GRI:** all its reference runs start with `deltaT` 1e-7 (same message, before any of them existed). Where a reference starts with 1e-7, the series begins there: this part of $u$ is the change from 1e-7 to 1e-8, from the one-reaction runs at the same inlet speed.
  - An entry over its limit after that goes to Aniruddh. The limits don't move. The bar and the limit of $u$ get harder to meet. The refinement rule would have become easier, because it allows our errors to grow by $u$; so it leaves this part out (section 8; orch, 2026-12-30, 23:10 UTC).
  - **Result, 2026-12-30** (record `o022-first-time-step`): the change is 3.6e-3 for CO$_2$ and H$_2$O at 0.1 s, twice that on 200x80, and 4.4e-4 at 0.2 s. At 0.1 s it puts CO$_2$, H$_2$O, $T$ and O$_2$ with GRI, and CO$_2$, H$_2$O and $T$ with one reaction, over the limit of $u$. From 0.2 s on every scored entry passes with it.
    So the new GRI reference to 0.1 s is made. One reaction gets one too (orch, 2026-12-30, 22:38 UTC, before any of its runs): maxCo 0.05, 0.025 and 0.0125 on 400x160 and 0.0125 on 200x80, with `deltaT` 1e-7. It replaces the present one at 0.1 s for all entries, whatever it shows. Until then 0.1 s is INCOMPLETE for both.
  - **Result with 1e-8 s, 2026-12-31** (record `o022-first-time-step-2`). At 0.1 m/s the change from 1e-7 to 1e-8 s is 1.1e-3 for CO$_2$ and H$_2$O at 0.1 s and 5e-5 at 0.2 s. No entry changes its verdict: 0.1 s stays INCOMPLETE, and from 0.2 s on every scored entry passes. At 0.2 m/s CH$_4$ and heat release of the one-reaction hold-out at 0.1 s go over the limit of $u$ and are INCOMPLETE.
    O$_2$, CO$_2$ and H$_2$O are within 3 % of theirs, on one side or the other: the direct change from 1e-6 to 1e-8 s decides, and it is evaluated after the timing. So 35 to 38 of the 40 entries pass, and none is a miss.
- An entry is INCOMPLETE while $u_q > b/4$ (at 0.1 s: $b/2$) or $u_q > e_q^\mathrm{OF}/2$. It then needs a better reference; neither the cap nor the bar moves.
  **$b/2$ at 0.1 s is Aniruddh's decision (2026-12-29, 04:21 UTC), made after the data at 0.1 s had been seen:** with one reaction $u$ of CO$_2$ and H$_2$O is 3.0e-3 there (record `o022-reference-one-reaction-400x160`), above $b/4$ = 2.5e-3, because the change with the time step does not fall
  at every halving. It holds for one reaction, GRI and the hold-out, and only at 0.1 s. $u$ still counts in full against us, and the caps and all other rules stay. If $u$ at 0.1 s comes out above $b/2$, it goes back to him.
  At 0.1 s the start still shows: eleven slightly different runs of our solver on 400x160 differ from OpenFOAM by 1e-3 to 1e-2 in $T$ (`o025-mass-feedback`). The rule does not see this, so the scorecard says it.
  This is a property of the case and not of one solver: while gas flows back in through the outlets (the first 10 ms), the state depends on the exact time steps. With GRI on 400x160, two extra snapshots at 5 and 10 ms, which only shift
  our time steps, change our own result at 0.1 s by 1.9e-3 (CO), and by at most 1.5e-4 at 0.2 s. On 100x40 and 200x80 the same shift changes 0.1 s by less than 1e-4 (record `a076-cold-cells`). So 0.1 s on 400x160 cannot
  tell two solvers apart below about 2e-3. $u$ and the cap stay as they are, and the first frozen run counts (orch, 2026-12-29).
  Record `o022-reference-one-reaction`, one reaction, 100x40 and 200x80 against finer meshes and steps: supported at 0.1, 0.2 and 0.5 s (largest change 1e-3 to 2e-3),
  not at 0.02 and 0.05 s (6e-3 to 2e-2). The tutorial's outlet condition makes the start depend on the mesh in both codes: a face with inflow is held at 293 K, which makes the cell contract and pull in more gas.
- **With GRI, OH and CO at 0.1 s are shown and not scored. This is Aniruddh's decision (2026-12-29), made after the data had been seen, and it makes passing easier.** The reason is $u$ and not our error: $u$ alone is 9.8e-3 for OH and
  7.2e-3 for CO, above the limit $b/2$ = 5e-3. A second reference run with a coarser start gives 7.7e-3 and 5.7e-3, also above it (record `o022-gri-reference-0p1s`). It comes from the first 10 ms, when gas flows back in
  through the outlets, on this mesh.
  With these $u$, ours + $u$ would be 1.5e-2 (OH) and 1.1e-2 (CO), above the cap of 0.01, so scoring them would not have passed.
  - It is a list of (variant, time, quantity) in `bench/eval/counterflow2d.json`, not a general rule: only these two, only at 0.1 s, only GRI. At 0.2, 0.3 and 0.5 s both are scored with the limit $b/4$ on $u$. One reaction is unchanged.
  - The scorecard still prints both in full at 0.1 s (ours, $u$, the sum, the bar, the TDAC tutorial's error), marked "reference too uncertain, not scored (Aniruddh, 2026-12-29)".
  - The hold-out with GRI shows the same two. If any other quantity has $u$ above its limit there, it goes back to Aniruddh. The list does not grow by itself.
  - The reference at 0.1 s is the run with the finer start (maxCo 0.05 up to 20 ms, then 0.1), which has the larger $u$. Orch fixed this on 2026-12-29, so that nobody picks the kinder run later.

**The two references** (0.1 m/s; the hold-out has its own, section 8). Both are OpenFOAM v2606 on 400x160, not our solver, so a common error of the two codes in the equations themselves would not show. Differences from the tutorial: smaller time steps; chemistry
balanced with transport (`cases/counterflow2d/openfoam/balanced/`), so that the settled flame does not depend on the step; linear solvers to round-off level; and with GRI the scheme `linear` for species and enthalpy, for the reason given in section 4.

| | one reaction | GRI |
|---|---|---|
| time step (maxCo) of the reference | 0.0125 at 0.1 s; 0.05 at 0.2 and 0.3 s; 0.1 at 0.5 s | 0.05 up to 20 ms, then 0.1 |
| mesh part of $u$ | 200x80 with the same steps | 200x80 with maxCo 0.1 (0.2 at 0.1 s) |
| step part of $u$ | 0.05, 0.025, 0.0125 at 0.1 s; 0.1, 0.05 after that, at 0.5 s on 200x80 | the two pairs above |
| asymmetry of $T$ at 0.1, 0.2, 0.3, 0.5 s [K] | 0.144, 0.178, 0.198, 0.184 | 2e-3, 5e-5, 3e-6, 1e-6 |
| largest $u$ as a share of its limit, same times | **381 %** (flame position; CO$_2$ and H$_2$O 132 %, $T$ 102 %), 64 %, 49 %, 61 % | **167 %** (CO$_2$; H$_2$O 166 %, $T$ 131 %, O$_2$ 113 %; OH and CO are not scored), 97 % (OH), 77 % (OH), 75 % (OH) |
| the same before the first time step was in $u$ | 151 %, 46 %, 47 %, 45 % | 95 %, 79 %, 59 %, 57 % |
| records (and `o022-first-time-step` for both) | `o022-reference-one-reaction-400x160`, `scored-accuracy-08a2fbcc` | `o022-gri-reference-0p1s`, `gri-0p2s`, `gri-0p3s`, `gri-0p5s` |

The flame position of one reaction at 0.1 s is INCOMPLETE because of its $u$; it is not a miss. Our own error (0.01346 mm) uses 98 % of the bar (0.01377 mm, OpenFOAM's error), so against this reference no smaller $u$ within reach would help.

**4. The baseline is OpenFOAM v2606 as shipped** (Aniruddh, 2026-12-28). OpenFOAM stands for the standard, quick way to do this, so our effort goes into our own solver, not into tuning it.
- *One reaction:* the tutorial `counterFlowFlame2D`. *GRI:* the tutorial with TDAC, `counterFlowFlame2D_GRI_TDAC`; plain GRI is quoted next to it (one run, and one with `Treact`, see below).
- Only the mesh, the number of ranks and the output may change. Ranks: 1, 2, 4 and 8, the fastest counts. The decomposition is the tutorial's kind (`hierarchical`), as square as the ranks allow.
- **It does not meet our bar.** At its shipped time step the settled flame is about 100 K too cold with one reaction (O-022). With GRI there is a second cause: its convection scheme uses one limiter for all
  53 species and $h$, which comes close to first-order upwind. On the tutorial mesh this alone raises the settled heat release by 2.3 %, from 2139.5 to 2188.3 W/m, and shifts $T$ by 8.6e-3 (GRI, record below). We have to meet the bar; it does not. The scorecard prints its errors next to ours.
- *Lightly tuned, reported next to the headline:* our solver's optimisation flags (`-O3 -march=native`), GAMG for the pressure, and `Treact` 500 K, each tried once, then all that helped together. Nothing else is searched.
- *Skipping cold cells, on both sides:* our solver integrates the chemistry of cells below 800 K less often (`keep_cold`, GRI only). OpenFOAM has a switch of the same kind, `Treact`, below which it skips the chemistry; the tutorial does not use it,
  the lightly tuned run does (500 K) for one reaction and plain GRI. TDAC ignores the entry: its own `solve` never reads it (v2606 source; orch tested it with v1912, 30 Dec 2026: identical files with none, 500 and 5000). So with TDAC only the other two are tried,
  and one plain GRI run with `Treact` 500 K stands next to the plain one, both marked as single runs.
- *Not compared:* faster open-source chemistry add-ons for OpenFOAM exist (DLBFoam, for example). The report says so.

**5. Sizes** are finer meshes of the same flame: 100x40, 200x80, 400x160. Copies of the flame would only repeat the same work. Accuracy is gated at each size that is scored, against the same reference.
- One reaction: headline 400x160. The tutorial mesh takes OpenFOAM 21 s on one core and is too small to say anything about parallel runs.
- GRI: headline 200x80. That is about 8 times the tutorial's 6062 s on one core, so roughly 13 core-hours per run with plain GRI and a third of that with TDAC. Plain GRI may be a single run, marked as such; the headline (TDAC) is repeated.
- **The headline has both codes on the same mesh.** Two more results stand next to it, in the same table and in every sentence that quotes it (orch, 2026-12-30, 17:45 UTC, after a check of these rules by `apratim`, before any timed run):
  - **A, the strict number:** the baseline on its own mesh, 100x40, against our solver on the headline mesh. The bar of section 3 is the error of exactly this run of OpenFOAM, so A compares the time of the run that sets the bar with the time of the run that meets it.
    On the headline mesh OpenFOAM pays for a finer mesh without a smaller time-step error.
  - **B, both codes on 100x40,** with our error there against the same reference. If our solver misses the bar on that mesh, B says so.
  - Both are timed by the rules of sections 6 and 7, with full repeats. One reaction gets the same two (100x40 against ours on 400x160). A factor is printed only if the verdict is CLAIMABLE; otherwise the scorecard prints the times and says that no speed-up is quoted.
  - Neither replaces the headline, and neither can turn a failed gate into a pass. If one of them is not measured, or our accuracy run on 100x40 is missing, the scorecard is INCOMPLETE.
  - *The accuracy run on 100x40* at 0.1 m/s is made once with the frozen solver, and the first run counts. It is not blind: before the freeze our solver ran well over a hundred times on this mesh, in development and to try out the scripts.
    With the frozen commit there was one start test of a single step (1e-5 s, one reaction).

**6. Ranks.** Both codes at 1, 2, 4 and 8 ranks on the same machine, each at its best. Strong and weak scaling are measured on one node; larger counts are PROJECTED (ADR-0007 D), including the chemistry's load imbalance and the all-to-alls of our pressure solve.
The headline comes from the one machine that has all four rank counts. If that machine's series ends INCOMPLETE, the result is the lower of the speed-ups on the two machines that are limited to 4 ranks, and it is stated as "up to 4 ranks" (orch, 2026-12-29, before any timing).

**7. Repeats.** Five, spread at most 5 %. For runs longer than an hour, three, spread at most 3 %. Always on an idle machine, with address randomisation off and a 60 s pre-burn, as in Phase 1.
Every run that counts has one value of the load before it and one of the time the processor throttled. A missing value, or more than 0.1 % of the run throttled, is a FAIL. If the machine does not report throttling, the scorecard prints "throttling not known" next to the run.
That must then hold for every run of the series: if throttling is known for one code or for some runs only, the scorecard is INCOMPLETE (orch, 2026-12-30), because a throttled run of OpenFOAM that nobody sees would make our speed-up larger.

**8. Guards against tuning to one flame.**
- *Fixed rules:* time-step rule, tolerances (including the reuse of chemistry: `keep_rate`, `keep_cold`) and scheme are the same at every size and in the hold-out.
  The error of this reuse is measured on the scored mesh and in the hold-out, and the scorecard shows the time with it and without any (`keep_rate = 0`). The time-step rule uses only quantities the solver computes (ADR-0011).
- *Hold-out:* both inlet velocities at 0.2 m/s instead of 0.1. Only the inlet velocities, the mesh, the process grid and run or output settings may change. Same bar, with its own reference. Both variants: on the headline mesh, 400x160 with one reaction and 200x80 with GRI.
  **For GRI this is Aniruddh's decision (2026-12-30, 19:06 UTC), made after a miss had been seen, and it makes passing easier.** Before, the GRI hold-out was on the tutorial mesh, 100x40. Seen: at 0.1 m/s the frozen solver misses the bar on 100x40, with CO$_2$ and H$_2$O at 0.1 s
  (record `tutorial-mesh-08a2fbcc`). No GRI run of ours at 0.2 m/s existed. The bar stays the tutorial on 100x40; the limits, the times and the reference stay.
  A GRI run on 100x40 at 0.2 m/s is made as well, once. It is printed next to the hold-out and gates nothing by its errors; without it the scorecard is INCOMPLETE.
  Neither code runs the hold-out before the time-step rule, the tolerances and the scheme are frozen. The freeze is a `DECISION:` log line with the commit.
  *Order (Aniruddh, 2026-12-30, 19:08 UTC):* the timing runs before the hold-out with GRI; before, the hold-out was to come first. Seen by then: no time and no hold-out result. The solver was frozen the day before, so no time can change what the hold-out tests. No speed-up is claimed before the hold-out has passed.
  **How its reference is made, fixed on 2026-12-29 before any run at 0.2 m/s (orch and aniruddh):**
  - *Mesh:* 400x160 for both variants, with 200x80 for the mesh part of $u$. For GRI, 200x80 would be too coarse a reference: at 0.1 m/s its $u$ is over the limit for the peak $T$ (all four times), CO and OH.
  - *Time step:* maxCo comes from `cases/counterflow2d/openfoam/choose_step.py`, from runs with the chemistry off on 400x160 at 0.2 m/s, judged at 10 ms and, for the smallest two steps, at 20 ms. Our solver plays no part in it. It holds for GRI. 
    **Result, 2026-12-30:** 0.2 and 0.1 are out. In both, false velocities grow, up to five times the real ones: from about 3.5 ms with 0.2 and from about 7.5 ms with 0.1. 0.05 is clean to 10 ms. Half the step, about twice the time to the breakaway:
    so 10 ms may be too short to judge 0.05, and 0.05 and 0.025 go on to 20 ms, with the same limits (orch, 2026-12-30, 14:54 UTC). If 0.05 fails there, both agents look again before any further run.
  - *One reaction:* maxCo 0.0125 at 0.1 s, 0.025 at 0.2 and 0.3 s, 0.05 at 0.5 s, each with the run at twice the step. At 0.5 s the pair (0.05 and 0.025) is measured on 200x80, as in the main reference.
    (Before step 0 the plan had 0.05 and 0.1 for the later times, as at 0.1 m/s; 0.1 is out.)
  - *GRI, steps, fixed on 2026-12-30 before any GRI run at 0.2 m/s (orch):* it holds if 0.05 passes step 0 at 20 ms.
    - Reference: 0.025 up to 20 ms, 0.05 up to 0.1 s, and after that 0.1 if the stability test passes, else 0.05.
    - Stability test: one reaction, 400x160, from the state at 0.1 s to 0.3 s with 0.1. It passes if, against the run with 0.05 from the same state, at 0.2 and 0.3 s $T$ agrees within 3e-3, the asymmetry is below 1 K and the largest velocities agree within 5 %. It enters no $u$.
    - Second run: 0.05 up to 0.1 s. The difference of the two at 0.1 s is the step part of $u$ there, and the start's share later (section 3). If $u$ asks for it, it goes on to 0.2 s with the reference's maxCo.
    - The pair on 200x80, for the step after the start: the first run has the reference's steps, the second has the same start up to 20 ms and half the reference's step from there on. So it also sees the step between 20 ms and 0.1 s, which is the same in both 400x160 runs.
  - *GRI, 0.5 s:* the reference runs to 0.3 s, and its state there also serves for 0.5 s. The change from 0.3 to 0.5 s of every gated quantity, measured on 200x80 at 0.2 m/s, is added to $u$ in full.
    If it is above a tenth of the limit of $u$ for any of them, the 400x160 run goes on to 0.5 s. This is decided before our hold-out result is compared with the reference.
  - *Symmetry:* the largest difference of $T$ between a cell and its mirror image about the midline is printed for every 400x160 reference, main and hold-out, at every gated time. Above 1 K the reference is not used before both agents have looked at it.
  - *Velocities (orch, 2026-12-30):* the largest $|U_x|$ and $|U_y|$ of a run and of its partner with the finer step must agree within 5 %, at 20 ms of step 0 and at every gated time. Otherwise the run is not used as a reference before both agents have looked at it. The asymmetry alone does not show an unstable step: it was 0.17 K in a run whose velocities were five times too high.
    If a GRI reference fails one of the two limits after 0.1 s, it goes back to its state at 0.1 s and on with 0.05.
  - *Mass and element totals:* the limits of 0.2 % hold in the hold-out as on the scored mesh, for both variants. On 100x40 they are printed, not gated: at 0.1 m/s our solver's mass is off by 0.355 % there and N by 0.36 %, in the first 0.2 ms.
- *The first run counts:* the first accuracy run of the frozen solver on each mesh is the one that is scored, because at 0.1 s a run could pass or fail by luck. A repeat needs a logged reason other than its result (a crash, a wrong setting),
  and the scorecard lists every run made since the freeze.
- *Refinement:* on the next finer mesh, our errors must not grow by more than $u_q$, taken **without** the part of OpenFOAM's first time step (section 3). That part came later and makes $u_q$ larger, which would have loosened this rule and turned one miss, the peak $T$ of one reaction at 0.1 s, into a pass.
- *Conservation:* the relative mass error stays below 0.2 % at every step on the scored mesh and is smaller on the next finer one. The totals of C, H, O and N, each against its boundary fluxes, stay below 0.2 % of the mass of the gas at every step on the
  scored mesh. The accuracy run measures them (`elements = 1`); the timed run need not, because measuring changes no result.

**9. What the scorer checks about its own input** (2026-12-30, before the first scorecard, from `apratim`'s check O-032, in which the scorer had accepted 17 of 19 doctored inputs). None of these makes passing easier.

| check | if not met |
|---|---|
| the bar comes from OpenFOAM on the tutorial mesh | FAIL |
| the finer run and the run on 100x40 are measured against the same reference, with the same $u$, as the scored run | FAIL |
| inlet speeds, and the mesh in every run's settings, are those of the spec and of the run's label | FAIL |
| every accuracy file is of the variant that is scored, and every time is a positive number | FAIL |
| the errors come from the run that counts, by name, in the list of runs since the freeze | FAIL |
| the scored run's settings say whether chemistry is reused (`keep_rate`) | INCOMPLETE |
| asymmetry at most 1 K, largest velocities within 5 % of the partner run, at every gated time | INCOMPLETE |
| the effect of OpenFOAM's first time step is known, and in $u$ unless it is below a tenth of its limit everywhere | INCOMPLETE |
| the change from 0.3 to 0.5 s, where the state at 0.3 s serves for 0.5 s, is in $u$ and at most a tenth of its limit | INCOMPLETE |
| one value of the load and one of the throttling for every timed run that counts (section 7) | FAIL |
| throttling is reported for every run of the series or for none | INCOMPLETE |

Each has a test in `bench/score_counterflow2d.py --self-test` that breaks a good input in this one way.

## Consequences
- The headline speed-up is against OpenFOAM at a larger error than ours. That is stated wherever it is quoted, together with A and B (section 5).
- We need a reference for four flames: both variants, each with its hold-out.
- `bench/score.py` is written for the channel. This case has its own spec file, `bench/eval/counterflow2d.json`, and scorer, `bench/score_counterflow2d.py`, which prints CLAIMABLE only if every gate passes. It also checks that the timed solver is
  the frozen one with the scored settings, and that OpenFOAM's dictionaries are as shipped apart from mesh, decomposition and output.
- What would make us revisit this: a cluster (then the headline size grows), or a gate that blocks a better design.
