# O-039: one timing plan for the changes that wait for the scorecards

**A plan and a check of the branches; no timings in here.** Fixed on 31 December 2026 (UTC). Runs only after the scorecards, when orch says so.

**Times known when this was written:** the frozen solver's GRI times (preliminary); for the chemistry builds the laptop kernel and orch's indication on one rank of an x86 machine (records `o038-chemistry-32-bits`, `orch-o038-avx512-indication`). The 5 % rules are older than orch's indication. For `rows`, `halo` and `v2` no clean time exists.

## What is timed
| build | commit | branch `apratim/...` | results |
|---|---|---|---|
| `frozen` | 08a2fbcc | (main) | |
| `rows` | 98d87707 | `O-033-pressure-rows`, #267 | as recorded in #267 |
| `halo` | 68cf5028 | `O-036-halo`, #276 | as recorded in #276 |
| `v2` | 92412a28 | `O-037-v2`: absolute stop, two all-reduces | changes at most 1.5e-6 (one reaction), 1.1e-4 (GRI): record `o037-second-version` |
| `c64`, `c64w`, `c32`, `c32w` | 2c3b3c64 | `O-039-v2-chem32`: `v2` + 806b259a (O-038), patch unchanged | `c64`: 17 digits identical to `v2`; `c32`: see the check below |

Each branch sits on the one before. `c64` and `c64w`: chemistry matrix in 64 bits, n and 2n cells per batch; `c32` and `c32w`: 32 bits, 2n and 4n cells (n = doubles per vector, 8 on the timing machine). `raw/build.sh` makes all eight.

## Series (full 0.5 s, 200x80, five repeats, output off)
| | builds | places | runs | length |
|---|---|---|---|---|
| **A** stack | `frozen`, `rows`, `halo`, `v2` | GRI and one reaction, 8, 4, 2, 1 ranks | 160 | 6.0 h |
| **B** chemistry | `c64`, `c64w`, `c32`, `c32w` | GRI, 4 ranks | 20 | 0.8 h |
| **C** check of the build chosen in B | it and `c64` | GRI and one reaction, 8 and 1 ranks | 40 | 1.6 h |

- **Together about 8.3 h.** A and B can be separated. From the frozen solver's GRI times (129, 71, 41, 26 s; preliminary), a guess for one reaction (25, 14, 8, 6 s) and 95 s around every run (seen in round one of the GRI timing). Repeated runs come on top.
- **Order:** at each place the builds run directly after one another, then the next place; five rounds of that.
- **Conditions:** those of the scorecards' timing: `bench/perf_counterflow2d.py` unchanged, same cores, 60 s pre-burn (the frozen solver for all), same cool-down, load log, disturbed or throttled runs repeated.
- **No 100x40:** its GRI runs last 5 s on 8 ranks, too short to see a few percent with certainty. The price: a loss that shows only there is not found.
- **Why five repeats:** with normal noise and no real difference, "later by more than the spread" is wrong in 3 % of the comparisons with three repeats and in 0.2 % with five (simulated). Series A has 40 comparisons.

## What decides (`raw/series.py judge` does exactly this)
Median of five; spread = (largest - smallest) / median. *Slower* = the median is later by more than the larger of the two spreads.
1. **#267, #276, `v2`:** each is merged if it is not slower than the build before it at any of the eight places. `#276` and `v2` must also not be slower than `frozen`, so that small losses cannot add up unseen. If one fails, it waits, and so do those above it.
2. **Wider batch:** adopted if `c64w` takes at least 5 % less than `c64`. **32 bits:** adopted if the better of `c32`, `c32w` takes at least 5 % less than the better of `c64`, `c64w`.
3. **The build chosen in 2** is merged if series C does not show it slower than `c64` at any place. (Added by me: 8 ranks have the fewest cells per rank, where wide batches probably fill worst.)
4. **A spread above 5 %** (or fewer than five runs that count) decides nothing: that place is repeated once with all its builds, and the new times replace the old ones, whatever they show. If that fails again, the change waits.

A gain at 1 to 8 ranks is not asked of the stack (it is expected at larger counts), and none is claimed from this series. Nothing here is a speed-up over OpenFOAM; a merged version needs its own accuracy runs and scorecards before a claim.

## Check of the stack's top (laptop, no timing)
- `c64` against `v2`, 17 digits, 100x40: all files and step lines identical; one reaction on 1 and 8 ranks to 0.5 s, GRI on 8 ranks to 0.1 s.
- `c32` over 0.2, 0.3, 0.5 s, 8 ranks, largest change of any judged quantity:

| case | against `v2` | against `frozen` | element totals (limit 2e-3 on 200x80) | mass error |
|---|---|---|---|---|
| one reaction 100x40 | 1.1e-6 | 9.3e-7 | 3.60e-3, as before | 3.55e-3 |
| one reaction 200x80 | 1.4e-6 | 9.4e-7 | 1.74e-3, as before | 1.70e-3 |
| GRI 100x40 | 1.2e-4 | 1.3e-4 | 3.61e-3, as before | 3.55e-3 |
| GRI 200x80 | 7.2e-5 | 7.0e-5 | 1.74e-3, as before | 1.70e-3 |

- `build.sh` was run on the laptop (n = 2): eight builds, all tests pass. `series.py` was run through the real harness with made-up runs (`raw/dry.py`): order, binaries and settings files are right. Its self-test covers the decision rules.
- **Not tested:** real runs of `series.py` on Linux. `build.sh` sets only `Release`; whoever runs it checks that compiler and flags are those of the scored binary.

## How to run
`LANES=8 build.sh REPO DIR`, then `series.py run A --bench REPO/bench --dir DIR --out OUT_A --setup SETUP.json --between "COOL-DOWN"`, the same with `B`, then `judge B OUT_B/perf.json`, then `C --chosen <build>`. One place again: `--only gri-8`.
SETUP.json holds `machine`, `cpus`, `load_log`, `packages` from the plan of the scorecards' timing.

## Approved by orch, 31 December, 22:51 UTC, with two conditions
All four additions are accepted, and the rules are fixed from here on. `aniruddh` runs the series after the scorecards.
- **Before it starts,** `aniruddh` looks for the reason why one rank was slow for a whole run (ours without reuse, 8 ranks). Otherwise rule 4 could stop the 8-rank places for a reason that has nothing to do with the builds.
- **One reaction on 8 ranks** runs for only some 6 s. If a place fails rule 4 twice there, it is reported as undecided, and orch decides with Aniruddh. The 5 % limit is not moved.
