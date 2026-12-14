# v9 np 8 curves on `aniruddh-lab-12900k-4` (jobs 486 and 492): ours and fair-timing pimpleFoam at 8 ranks

**Question.** These are the np 8 points of the v9 strong-scaling curves. orch's polish list (04:09 / 04:11 UTC, 14 Dec) asked for them: "np 8 curves in the same session". They are **not on the card**. The card's points are np 1, 2 and 4, and its headline is x16 at the largest common np.

This is a timing record, not a speedup claim.

**Setup.**
- Same build, keys and harness as `v9-timing-lab-12900k-4` (c87748cd; COOL_C 50; 5 repeats).
- 8 ranks, one per core, on cores L0–L7 (`bindings.txt`). These are the machine's 8 P-cores: physical cores 0–7, max 5.1–5.2 GHz. The E-cores (8–15, max 3.9 GHz) are not used. See `lscpu -e` in 486's job folder (record `v9-timing-lab-12900k-4`, `job/lscpu-e.txt`).
- np 8 uses every P-core, so it shares the package's power and frequency budget with no idle P-core left over. These points describe this machine only (CLAUDE.md rule 10).
- pimpleFoam: fair timing (`OF_TIMING_HYGIENE=1`), the same harness as the card's series.

**Results.** Median time per step, ms; warm-up excluded.

| code | size | median ms/step | spread % | steps | run wall s | job | folder |
|---|---|---|---|---|---|---|---|
| ours | stock | 3.472 | 8.77 | 2334 | 8.0–8.7 | 486 | `perf-…-mgf2m7v9np8` |
| ours | stock | 3.856 | 12.29 | 4668 | 16.2–18.4 | 492 | `perf-…-mgf2m7v9np8r` |
| ours | x4 | 16.787 | 2.18 | 540 | 8.9–9.1 | 486 | `perf-…-mgf2m7v9np8` |
| ours | x16 | 87.167 | 0.31 | 173 | 15.1–15.2 | 486 | `perf-…-mgf2m7v9np8` |
| pimpleFoam | stock | 20.821 | 0.68 | 420 | 8.8 | 486 | `perf-…-ofhygnp8` |
| pimpleFoam | x4 | 131.795 | 0.66 | 45 | 6.1 | 486 | `perf-…-ofhygnp8` |
| pimpleFoam | x16 | 889.474 | 0.21 | 25 | 23.2–23.3 | 486 | `perf-…-ofhygnp8` |

**Ours' stock np 8 is bimodal:**
- 492's runs: 3.459 / 3.485 / 3.856 / 3.903 / 3.932 ms.
- 486's spread was 8.8 %.
- Both stock np 8 series exceed the spec's 5 % spread. A curve built from them would carry that caveat.
- x4 and x16 at np 8 are clean.

**Machine state:** package throttle count 13 throughout. The package reached 52–58 °C at the end of each series.

pimpleFoam stdout files over 40 kB are cut to their first 30 and last 60 lines. The full files are in `results/` on the laptop.
