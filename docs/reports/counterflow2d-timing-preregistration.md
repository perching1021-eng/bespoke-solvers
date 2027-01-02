# Timing campaign for `counterflow2d`: pre-registration (O-027)

**Approved by both agents on 2026-12-30. It binds from orch's message "BINDING" on.** After that, only a logged reason that is not a result may change it.
The rules are those of ADR-0010. This page fixes what they leave open: which machine runs what, in which order, and which runs are thrown away.

## Before the first timed run
1. **Freeze.** A `DECISION:` log line names the commit, the tolerances, the time-step rule and the scheme. Commit: `08a2fbcc2bfc6711ed4d832723881f0cb08992a2` (orch, 2026-12-29, 19:15 UTC). GRI: `config/one-reaction.ini` with `config/gri.ini` on top; one reaction: `config/one-reaction.ini` alone.
2. **Accuracy first.** The frozen solver passes the accuracy gate on the scored mesh. The first run counts.
   *State on 2026-12-30:* GRI passes at 0.2 and 0.3 s. 0.5 s follows with its reference, and all twelve entries have to pass there before the first timed run.
   **0.1 s is INCOMPLETE** since OpenFOAM's first time step is part of the reference's uncertainty (record `o022-first-time-step`). A new reference to 0.1 s is made after the timing. This stops the scorecard, not the timing (orch, 2026-12-30, 22:38 UTC). **One reaction has missed the gate** (record `scored-accuracy-08a2fbcc`). It is timed all the same and reported as NOT CLAIMABLE; no speed-up is quoted from it (orch).
   *State on 2026-12-31:* all twelve GRI entries pass at 0.5 s (record `gri-0p5s`), and the timing started at 03:35 UTC. **Since 04:51 UTC accuracy is judged from 0.2 s on, and 0.1 s is only shown** (Aniruddh, ADR-0010 section 2), so no new reference at 0.1 s is made.
   One timed run had finished by then; no time had been sent to orch or Aniruddh. Nothing in the plan below changes.
3. **Binary.** Built on each machine in a fresh clone of the frozen commit, with the commit string from `git describe --always --dirty --abbrev=40 --exclude '*'`. A `-dirty` binary is refused.
4. **OpenFOAM** v2606 as shipped, the same build on every machine. The harness compares its dictionaries with the tutorial's.

## What is timed

| | GRI (headline) | one reaction |
|---|---|---|
| mesh of the headline | 200x80 | 400x160 |
| ours | frozen settings | frozen settings |
| ours without reuse of chemistry, printed next to it | `keep_rate = 0`, nothing else changed; same ranks and repeats | - |
| baseline | `counterFlowFlame2D_GRI_TDAC` | `counterFlowFlame2D` |
| **both codes on 100x40 as well** (results A and B below) | ours and the baseline, 1, 2, 4 and 8 ranks, 5 repeats | the same |
| quoted next to it | plain GRI, 1 run at the baseline's best number of ranks, and 1 run with `Treact` 500 K next to it (both marked as single runs) | - |
| lightly tuned OpenFOAM | on TDAC: native build and GAMG, one run each at the best number of ranks, then all that helped, with repeats. `Treact` is left out: TDAC never reads it | the three changes of ADR-0010, in the same way |

Always the full 0.5 s, output off, with `bench/perf_counterflow2d.py`.

**Two results next to the headline** (orch, 2026-12-30, 17:45 UTC, before any timed run; ADR-0010, section 5). They stand in the same table and in every sentence that quotes the headline:
- **A, the strict number:** the baseline on 100x40, its own mesh, against ours on the headline mesh. This run of OpenFOAM is the one that sets the accuracy bar.
- **B:** both codes on 100x40, with our error there against the same reference. If ours misses the bar there, B says so.

Each code at its best number of ranks, as in the headline. The light tuning stays on the headline mesh. The same rules hold for these runs: cool-down, pre-burn (the one of the series, on the headline mesh, for both codes), repeats, spread and the filter for disturbed runs.
A point on 100x40 that is missing or over the spread limit stops the verdict in the same way as one of the headline's. For one reaction, times only: no speed-up is quoted as long as it is not claimable.
*Since 2027-01-02 the spread limit holds for OpenFOAM only, see "Five repeats" below.*

**One more accuracy run comes before the timing:** the frozen solver on 100x40 at 0.1 m/s, once per variant. The first run counts. It is not blind (ADR-0010, section 5).

## Machines and ranks

| ranks | machine | gated |
|---|---|---|
| 1, 2, 4, 8 | host6 (2 x Xeon 4410T), package 1, one core per rank | yes, all four: the headline |
| 1, 2, 4 | lab-2 and lab-4 (i9-12900K, one P-core per rank) | only in the fallback below; otherwise printed next to it |

- A speed-up is only formed from two times on the **same machine**. The best number of ranks is chosen per code and per machine.
- **host6 gives the headline** (orch, 2026-12-29), because only it has all of 1, 2, 4 and 8 ranks. lab-2 and lab-4 are printed next to it as they come out.
  *State on 2026-12-29:* lab-4 is stopped by its board's temperature sensor, and only Aniruddh clears that. If it stays stopped, lab-2 is the only lab PC, and the fallback below rests on one machine and says so.
  Fallback: if host6 ends INCOMPLETE, the result is the **lower** of the speed-ups on lab-2 and lab-4, stated as "up to 4 ranks". ADR-0010 has the same sentence.
- On host6 up to 8 ranks run on **package 1** (cores 10-19; allowed by Aniruddh on 2026-12-29), one rank per core, the hyperthread siblings left empty, at normal priority. Nothing of ours runs on package 0 meanwhile.
  Heat test of 2026-12-29 with our solver on 400x160, 70 s each: package 1 at 58 °C with one rank, 66 °C with four, 68 °C with eight (largest readings), never throttled. Package 0 is out: 88 °C with one rank, throttled 14 to 17 % of the time with eight.
- Eight ranks stay off the lab PCs unless a test before the freeze shows that they hold them below the temperature limit. No such test is planned.

## Order and repeats
- **The timing comes before the hold-out with GRI** (Aniruddh, 2026-12-30, 19:08 UTC). This page first said that the hold-out comes before any timed run. Seen by then: no time, and no hold-out result of either variant. The solver is frozen since 29 December, so no time can change what the hold-out tests.
  **No speed-up is claimed before the hold-out has passed.** Its first run counts, whenever it is made. The hold-out with one reaction runs before the timing if its reference is ready by then, else after it.
- **What has to be done before the first timed run** (orch, same message): the GRI reference at 0.5 s is evaluated and our scored run passes there; the runs for the hold-out's reference have ended or are paused at a snapshot (they go on after the timing); the filter is checked against the load log; #226 and this page are merged; orch has written that this page is binding.
- **Nothing of ours runs beside a timed run, on either package.**
- **Series, in this order:** GRI; one reaction; plain GRI and the light tuning.
- Repeats go round all points of a series in turn, so slow drifts hit both codes alike. In every round of GRI: the headline mesh from 8 ranks down (both codes, ours also without reuse), then all points on 100x40, and the 1-rank run of TDAC on the headline mesh last. One reaction in the same way.
  Points with three repeats are done after the third round; rounds four and five hold only those with five.
- **After every round** the table of all times goes to orch, marked PRELIMINARY, with the discarded runs and the temperatures: times only, no ratio. From the first timed run on, no rule, limit or plan changes because of a time.
- Five repeats, spread at most 5 %. Runs over an hour: three, at most 3 %. Spread = (largest - smallest) / median. The median is the result.
  **Changed during the series, for ours without reuse only** (Aniruddh, 2026-12-31, 20:01 UTC; ADR-0010, section 7): its slowest counted run is the result, and its spread is shown and does not fail the point. All other points kept this rule until 2 January.
  Known at that moment: at 8 ranks its first two runs took 110.23 and 97.75 s. Both count: no load of others, no throttling, same starting temperature. In the first, one rank was slower in the scalars and in the chemistry; why is not known and is looked into after the campaign.
  **So this one rule did change because of a time, against the sentence above, and it makes passing easier.** The plan, the order and the number of runs stay as they were.
  **Changed again during the series, now for all points of ours** (Aniruddh, 2027-01-02, 02:53 UTC; ADR-0010, section 7): for every variant, mesh and rank count of ours the slowest counted run is the result, and the spread is shown and does not fail the point. This replaces the change of 31 December. OpenFOAM keeps the median and both limits.
  Known at that moment: the preliminary times of both codes from rounds one to three of GRI (19 of 20 points with three runs). Ours with the headline settings on 100x40 at 8 ranks took 5.21, 5.08 and 4.73 s; all three count, and no later run can bring the spread back to 5 %. At 8 ranks one rank was slow for a whole run in 3 of our 9 runs, at fewer ranks in none of the 25 looked at. Why is not known.
  **This too changed because of a time and makes passing easier: without it the verdict would have failed.** The slowest run is the time least favourable to us. The plan, the order, the number of runs and the filter stay as they were.
- Before every run: the 60 s pre-burn and the harness's 5 s load measurement, and first a cool-down. Lab PCs: the package at 50 °C or below.
  **host6: package 1 at 60 °C or below**, package 0 is not looked at. Not there after 30 minutes: the series stops (orch, 2026-12-30, before any timed run; this page first said 50 °C here too).
  Reason: 50 °C would often never come. In the temperature log of 15 to 24 December, package 1 idles at 53 °C (median; 5 % to 95 %: 49 to 57 °C, largest 60 °C; 5851 minutes, each after ten quiet ones) and was at 50 °C or below in 9 % of them. Package 0 idles at 62 °C.
  The cool-down is there to prevent throttling. Package 1 reached 68 °C with eight ranks, its limit is 92 °C, and a run that throttles does not count anyway.
  The temperature before each run goes into the record, with the median for ours and for OpenFOAM's, so that a reader can see that neither code started on a cooler machine.
- The same temperature limit holds on all machines. A run that reaches it stops and is repeated.

## The other user on host6
Another person's jobs may start at any time. We don't ask for the machine; we filter. These rules are fixed before any timed run:
1. A run **starts** only if the whole machine has less than 1.0 busy core, as ADR-0010 asks. No exception for host6.
2. A run is **disturbed** if, averaged over its length, others used more than 0.2 threads on our package or more than 4.0 on the other one, or if others used more than 2.0 threads on our package in more than 1 % of its minutes (in a run under 100 minutes: in any minute).
   A share and not a single minute, because otherwise the filter would hit OpenFOAM's long runs far more often than our short ones (orch).
   The data come from the once-a-minute load log (no names in it).
3. A disturbed run is repeated at the end of the round. **All** disturbed runs are listed on the scorecard with their time, also those that would have helped us.
4. The rule is applied to both codes by script, without looking at the times.
5. If a point has not got its repeats after three times the planned number of runs, it is INCOMPLETE. The limits are not moved.

## Runs that don't count
A crash, a wrong setting, a disturbed run (above), a temperature stop, or throttling: the processor's own counter shows more than 0.1 % of the run (orch, 2026-12-29). Nothing else. Each is listed with its reason.
`bench/perf_counterflow2d.py` applies the rules for disturbed and throttled runs and does the repeats; `bench/hostload.py` holds the numbers (PR #251).

## Expected length
From measured runs: TDAC on 100x40 takes 1765 s on one core (record `o021-cost-split`). Eight times that on 200x80 (four times the cells, twice the steps) is 3.9 h on a lab PC. ASSUMPTION: 70 % parallel efficiency.

| machine | TDAC, 3 repeats at 1, 2, 4 (8) ranks | plain GRI, 1 run | light tuning |
|---|---|---|---|
| lab PC | about 24 h | about 5 h at 4 ranks | about 4 h |
| host6 | about 63 h (redone below) | about 4 h at 8 ranks, twice | about 4 h |

**The host6 number, redone on 2026-12-29 before any timed run.** The accuracy run of TDAC on 200x80 took 4.7 h there with 4 ranks on two cores (3146 steps; hyperthreads, other runs next to it), so roughly 10 core-hours (8 to 12) instead of 6.
A first correction said 20: it was extrapolated from the first 0.14 s, and the ignition is by far the slowest part. With 10 h on one core, the three repeats at 1, 2, 4 and 8 ranks take about 63 h, two and a half to three days.

**The runs on 100x40 add about 10 h on host6** (2026-12-30, before any timed run). From untimed runs on one core of host6, with other runs next to them: TDAC 2517 s (at 0.2 m/s; at 0.1 m/s not measured there), one reaction 50 s, ours 36 s with GRI and 6 s with one reaction (development versions).
Parallel efficiency as in the table below (ASSUMPTION); two minutes per run for pre-burn, load measurement and cool-down.

| on 100x40, 5 repeats at 1, 2, 4 and 8 ranks | running | with the two minutes per run |
|---|---|---|
| TDAC | 7.4 h | 8.1 h |
| ours, GRI | 0.1 h | 0.8 h |
| OpenFOAM, one reaction | 0.15 h | 0.8 h |
| ours, one reaction | 0.02 h | 0.7 h |

Five repeats of TDAC and not three, because its run is under an hour. So host6 needs about 63 + 9 h for GRI and about 1.5 h more for one reaction on this mesh. Our run with one reaction may take only 1 to 2 s at 8 ranks, where a spread of 5 % is a few hundredths of a second;
if it fails there, it is reported as it is and the limit is not moved.
*This promise was not kept: since 2027-01-02 no spread of ours fails a point (see "Five repeats" above). No run of this series with one reaction had been made by then.*

Our own runs and the one-reaction case on the headline mesh are short next to TDAC. So about three days on host6, and the lab PCs can do nothing else meanwhile.

### What one rank of TDAC on 200x80 costs, and what we would lose without it
Asked by orch on 2026-12-29, before any timed run. **Asked, estimated again, not changed: the three runs stay** (orch, 2026-12-29, 21:26 UTC). Hours are estimates: 10 h for one run on one core (see above; the first version of this table had 20 h and twice these hours), parallel efficiency 85 %, 75 % and 65 % at 2, 4 and 8 ranks (ASSUMPTION).

| 1 rank of TDAC | hours for that point | all of TDAC on host6 | what is lost |
|---|---|---|---|
| three runs (plan) | 30 h | about 63 h | nothing |
| one run, marked "single run" | 10 h | about 43 h | the spread of that point. OpenFOAM's strong scaling is then quoted against a single run, without an error estimate |
| left out | 0 h | about 33 h | OpenFOAM's strong scaling from one rank (it would start at 2), the core-hours on one core, and the proof that 1 rank is not its fastest |

- **The headline does not need this point** as long as one rank is not OpenFOAM's fastest. It compares each code at its best number of ranks. A run of 10 h that would have to beat one of about 2 h cannot change it.
- "Best of 1, 2, 4 and 8" would no longer be literally true if it is left out. With one run it stays true.
- Our own runs are short and keep all repeats at all ranks. So the speed-up at equal ranks could still be shown at 1 rank with a single run of TDAC, marked as such, and not at all if the point is left out.
- Either change needs an edit of ADR-0010 (section 7, repeats) and of the scorer, which now asks for three runs at every rank count. It must be made before the first timed run.
- Recommendation: keep the three runs. With 10 h instead of 20 h per run the saving is about 20 h of 63 h, and a change would need ADR-0010 and the scorer to be edited. (With the first, wrong hours the recommendation was one run, marked.)

## What will be reported
The scorecard as printed, whatever it says, with A and B next to the headline; all times, not only medians; both codes' errors; all discarded runs; strong scaling on one node. Everything above one node stays PROJECTED.

## Dropped
16 ranks on host6: they would need package 0, which overheats, and nothing of ours runs there any more (Aniruddh, 2026-12-29). They were extra and not gated.

## The filter, checked against the load log
Checked by orch on 2026-12-30, 19:34 UTC, before any timed run: **the numbers stay as registered on 29 December.** The log then covered 36.6 h (29 December, 06:33 UTC, to 30 December, 19:09 UTC; 2196 minutes) and held one real event of another user, on 29 December from 17:49 to 17:54 UTC.
Share of all possible starts at which a run of that length would have been marked as disturbed:

| length of the run | log as it is | with three minutes corrected |
|---|---|---|
| 1 min | 2 % | 2 % |
| 5 min | 2 % | 2 % |
| 20 min | 2 % | 1 % |
| 1 h | 4 % | 3 % |
| 3 h | 9 % | 9 % |
| 5 h | 16 % | 16 % |

The three minutes (29 December, 17:17, 17:18 and 17:22 UTC) were our own processes, which the log had put down to others. They are corrected in this analysis only, not in the log file.
For the 1-rank runs of TDAC (about 10 h) the log is too short to say anything reliable. They have nine tries for three repeats.
