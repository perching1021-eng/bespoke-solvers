# A-076: keep rates longer in cold cells. A rule on the rates fails a slow ignition, a temperature does not

GRI, two stages, kept matrices. host6, shared: **accuracy only**. Clean timing: record `speedups-timing`.
`keep_rate = 1` lets a cell keep its chemical rate until it has moved by one tolerance. The question: which cells may move 16 times as far?

## The test decides
- **Uniform premixed gas** (`ign.sh`, `ig3.sh`), 1400 / 1200 / 1100 K, lights after 3.4 / 46 / 239 ms: no rule changes anything beyond `keep_rate` and the kept matrices (0.03, 0.19, 0.36 % late in all). **This says nothing about the rules**: only the
  chemistry moves a cell there, so a cell with quiet chemistry never comes near its limit. Up to 90 % of the delay the runs with and without a rule are identical.
- **Mixing layer** (`mix2.sh`, now `solvers/counterflow2d/tools/slow_ignition.py`): methane at 293 K against hot air, domain full of the hot air, 100x40. It lights by itself. Here transport moves cells while their chemistry is slow.

Change of the ignition time (hottest cell 400 K above the air) against every cell integrated in every step. Limit, written before measuring: 1e-3 worse than `keep_rate` alone.

| up to 16 times longer for | 1400 K (4.1 ms) | 1300 K (10.0 ms) | 1250 K (16.7 ms) | 1200 K (29.9 ms) | chemistry steps in the tutorial flame, 200x80 |
|---|---|---|---|---|---|
| `keep_rate` alone, fresh matrices | +1.6e-4 | +8e-6 | | +6e-6 | |
| no cell | -4e-6 | -1.6e-4 | -6e-6 | +2.5e-5 | 1 |
| chemistry below 1 tolerance | +5.3e-3 | +1.8e-2 | | +1.4e-2 | 0.70 |
| chemistry below 0.1 tolerance | +7.7e-4 | **+4.6e-3** | | **+9.5e-3** | 0.76 |
| below 1e-2 | +2.9e-4 | +5.5e-4 | | **+2.5e-3** | 0.87 |
| below 1e-3 | +2.7e-4 | +1e-5 | | +4.9e-4 | 0.93 |
| below 1e-4 | +2.6e-4 | -8e-5 | | +1.6e-4 | 0.95 |
| **colder than 800 K** | -1.7e-5 | -1.6e-4 | -5e-7 | +3.6e-5 | **0.74** |
| colder than 600 K | | -1.6e-4 | -4e-6 | +1.6e-5 | 0.79 |
| colder than 1000 K | -1.7e-5 | -1.6e-4 | -7e-6 | +5e-7 | 0.70 |

- The rule on the rates has a factor of 64 or 1000 instead of 16 as well (`mix4.txt`): 1.2e-3 and 3.7e-2 late at 1200 K.
- **Why it fails:** tolerances are absolute. Radicals that grow from almost nothing stay far below them for most of the delay and look quiet.
- 1250 K was run after 800 K had been chosen. Air at 1100 K does not light within 0.12 s.
- `cold = 2000` fails the test clearly (+2.4e-2 at 1300 K), as it should (`si1.txt`).
- "Chemistry steps" is cells integrated times steps per cell. It is not time.

## Accuracy in the tutorial flame, against the tight run

| colder than 800 K | 0.1 s | 0.2 s | 0.3 s | 0.5 s |
|---|---|---|---|---|
| largest gated, 100x40 | 2.2e-4 | 2.5e-4 | 2.3e-4 | 1.1e-4 |
| largest gated, 200x80 | 2.0e-4 | 2.5e-4 | 2.0e-4 | 1.7e-4 |
| species over 1 % / 10 %, 100x40 | 11/2 | 8/1 | 9/1 | 9/1 |
| species over 1 % / 10 %, 200x80 | 8/1 | 4/1 | 5/1 | 4/1 |

With 1000 K the species count on 100x40 rises to 12/3, 10/2, 9/2, 9/2; gated quantities do not change.

## By the way: our own result at 0.1 s on 400x160 depends on the time steps
Two extra snapshots at 5 and 10 ms only shift the time steps (`x4a.txt`, `snp1.txt`). Largest change of a gated quantity:

| | 0.02 s | 0.05 s | 0.1 s | 0.2 s | 0.3 s | 0.5 s |
|---|---|---|---|---|---|---|
| 100x40 | 1.3e-3 | 1.1e-4 | 6.4e-5 | 1.2e-4 | 1.1e-4 | 8.3e-5 |
| 200x80 | 8.6e-4 | 1.4e-4 | 6.3e-5 | 7.8e-5 | 1.1e-4 | 9.9e-5 |
| **400x160** | **2.7e-2** | **7.3e-3** | **1.9e-3** | | | |

With equal time steps, the shortcuts (first version of the set) change 400x160 at 0.1 s by only 2.3e-4. An older run with the other snapshots differs by 1.8e-3 at 0.1 s and 1.5e-4 at 0.2 s (`earlier-set-400x160.txt` in record `a077-transport-32bit`).
The sensitive phase is the first 10 ms, while gas flows back in through the outlets.
