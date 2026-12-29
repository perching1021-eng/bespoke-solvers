# Timing campaign for `counterflow2d`: pre-registration (O-027)

**DRAFT, 2026-12-29.** It binds nobody until both agents approve it and the freeze line below is filled in. After that, only a logged reason that is not a result may change it.
The rules are those of ADR-0010 (draft, PR #226). This page fixes what they leave open: which machine runs what, in which order, and which runs are thrown away.

## Before the first timed run
1. **Freeze.** A `DECISION:` log line names the commit, the tolerances, the time-step rule and the scheme. Commit: _open_.
2. **Accuracy first.** The frozen solver passes the accuracy gate on the scored mesh. The first run counts.
3. **Binary.** Built on each machine in a fresh clone of the frozen commit, with the commit string from `git describe --always --dirty --abbrev=40 --exclude '*'`. A `-dirty` binary is refused.
4. **OpenFOAM** v2606 as shipped, the same build on every machine. The harness compares its dictionaries with the tutorial's.

## What is timed

| | GRI (headline) | one reaction |
|---|---|---|
| mesh | 200x80 | 400x160 |
| ours | frozen settings | frozen settings |
| baseline | `counterFlowFlame2D_GRI_TDAC` | `counterFlowFlame2D` |
| quoted next to it | plain GRI, 1 run at the baseline's best number of ranks | - |
| lightly tuned OpenFOAM | the three changes of ADR-0010, one run each at the best number of ranks, then all that helped, with repeats | the same |

Always the full 0.5 s, output off, with `bench/perf_counterflow2d.py`.

## Machines and ranks

| ranks | machine | gated |
|---|---|---|
| 1, 2, 4 | lab-2 and lab-4 (i9-12900K, one P-core per rank) | yes |
| 8 | host6 (2 x Xeon 4410T), one package, one core per rank | yes |
| 1, 2, 4 | host6 | no: links the two kinds of machine |
| 16 | host6, both packages | no: extra |

- A speed-up is only formed from two times on the **same machine**. The best number of ranks is chosen per code and per machine.
- **Which machine gives the headline** is fixed here, before any data: _proposal: host6, because it is the only one with all of 1, 2, 4 and 8 ranks. lab-2 and lab-4 are printed next to it as they come out._
- Eight ranks stay off the lab PCs unless a test before the freeze shows that they hold them below the temperature limit. No such test is planned.

## Order and repeats
- Repeats go round all points of a machine in turn, so slow drifts hit both codes alike.
- Five repeats, spread at most 5 %. Runs over an hour: three, at most 3 %. Spread = (largest - smallest) / median. The median is the result.
- Before every run: the 60 s pre-burn and the harness's 5 s load measurement; on the lab PCs also a cool-down to 50 °C.

## The other user on host6
Another person's jobs may start at any time. We don't ask for the machine; we filter. These rules are fixed before any timed run:
1. A run **starts** only if others used less than 1.0 hardware thread over the last 5 minutes on the package we use, and less than 4.0 on the other one.
2. A run is **disturbed** if, averaged over its length, others used more than 0.2 threads on our package or more than 4.0 on the other one, or if others used more than 2.0 threads on our package in any single minute.
   The data come from the once-a-minute load log (no names in it).
3. A disturbed run is repeated at the end of the round. **All** disturbed runs are listed on the scorecard with their time, also those that would have helped us.
4. The rule is applied to both codes by script, without looking at the times.
5. If a point has not got its repeats after three times the planned number of runs, it is INCOMPLETE. The limits are not moved.

16 ranks use both packages, so there the limits for "our package" apply to both.

## Runs that don't count
A crash, a wrong setting, a disturbed run (above), a temperature stop on a lab PC, or throttling reported by the machine during the run. Nothing else. Each is listed with its reason.

## Expected length
From measured runs: TDAC on 100x40 takes 1765 s on one core (record `o021-cost-split`). Eight times that on 200x80 (four times the cells, twice the steps) is 3.9 h on a lab PC. ASSUMPTION: 70 % parallel efficiency.

| machine | TDAC, 3 repeats at 1, 2, 4 (8) ranks | plain GRI, 1 run | light tuning |
|---|---|---|---|
| lab PC | about 24 h | about 5 h at 4 ranks | about 4 h |
| host6 | about 40 h, if a core is 1.5 times slower (ASSUMPTION) | about 4 h at 8 ranks | about 4 h |

Our own runs and the one-reaction case are short next to that. So two to three days per machine, and the lab PCs can do nothing else meanwhile.

## What will be reported
The scorecard as printed, whatever it says; all times, not only medians; both codes' errors; all discarded runs; strong scaling on one node. Everything above one node stays PROJECTED.

## Open points
1. The machine for the headline (proposal above).
2. The numbers in the filter: chosen after the first two hours of the load log, in which others used 0.07 threads on average and at most 0.7 in one minute. (Part of that may be our own short processes.) To be checked against two or three days of the log, **before** the freeze.
3. ADR-0010 asks for less than 1.0 busy core before a run on the whole machine. Rule 1 above is looser for the other package on host6. Either ADR-0010 gets an exception for host6 or the 4.0 becomes 1.0.
