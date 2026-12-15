# Run: h6-triad-s1curve (A-068, prereg addendum 1: package 1's triad curve for the np 1–8 predictions)

**Question:** What triad bandwidth does host6's package 1 give to 1, 2, 4 and 8 ranks packed on its free cores? Package 1 is the one
the other user's service runs on.

**Setup:**
- `ch395 --mode triad` (`core/triad.cpp`): STREAM triad, 128 MiB per array per rank, best of 20 inside each run, 1 OpenMP thread per
  rank. Bytes are counted the STREAM way ($3 \times 8$ B per element), as in `h6-triad-s0`.
- One rank per physical core, bound to the core with `mpirun --map-by pe-list=<cores>:ordered` (`h6map.sh`, copied here).
- The core of the service's busy thread is detected at each launch and never used. The exact cores of each run are in
  `bindings.txt`, the state before each repeat in `state.txt`, and the NUMA layout in `numa.txt`. 5 repeats per point, queue slot X.
- **The service's thread moved during this run.** It sat on core 14 until np 2's first repeat (09:01:1x UTC), then on core 16 for the
  rest (`state.txt`). Its affinity is all of package 1 (CPUs 10–19 and 30–39). Detection ran at each launch, so:
  - np 1, 2 and 4 used cores 10–13;
  - np 8 used 10–15, 17 and 18, i.e. core 14 while the service was on 16.
- **This is a re-run.** The first attempt (job `011`, 08:51 UTC) found the busy core from the service's *main* thread (cpu 13/33)
  instead of its busy thread. So its np 4 and np 8 put a rank on the service's core 14. It is discarded and not recorded; orch was
  told (A-068 incident, 08:58 UTC).
  - Incident (orch, 09:16 UTC): 10 runs of about 2 s each shared core 14 with the service before detection was fixed, and none
    of them is used as evidence.
  - `h6map.sh` and `h6state.sh` now detect by thread (`ps -eLo`), and this job refused to start without that.
  - The morning records `h6-triad-s0`, `-s1` and `-2s` were checked run by run: all 45 detected core 14 and none used it.
- Other users' load: 140–250 % of one core before the repeats, almost all of it the service (`state.txt`).
- Thermal: package 0 at 66–67 °C, package 1 at 53–54 °C. The throttle counters did not move (`clocks.txt`).
- Build: 807f255, Release, gcc 11.4, `-march=native`, Open MPI 5.0.11. Hostname and paths are redacted to the machine id.

**Result** (GB/s from the median best-of-20 time; spread = (max − min)/median of those times):

| ranks (package 1) | GB/s | per rank | spread | package 0 (`h6-triad-s0`) |
|---|---|---|---|---|
| 1 | 15.7 | 15.7 | 4.8 % | 14.7 |
| 2 | 25.6 | 12.8 | 0.6 % | 25.8 |
| 4 | 35.8 | 9.0 | 0.6 % | 35.9 |
| 8 | 40.1 | 5.0 | 0.1 % | 40.2 |

**Conclusion:**
- At 2, 4 and 8 ranks the two packages give the same bandwidth, within 0.6 %.
- At 1 rank package 1 is 6.9 % higher. Its 5 repeats split into two groups: 0.0266 s (r0, r1) and 0.0255 s (r2–r4), i.e. 15.1 and
  15.8 GB/s. The discarded first attempt gave 15.1 at np 1 on the same core.
- Under addendum 1 (re-derive if any np differs by more than 5 %), `predict.py` was re-run with `H6_S1=1:15.71,2:25.64,4:35.80,8:40.05`
  and nothing else changed.
  - Only the np 1 predictions move. The x16 np 1 speedup goes from 9.3 to 9.0–9.1.
  - np 2–18 move by ≤ 0.05.
  - The re-derived table goes to orch in addendum 2, before the scaling job.

**Next:** addendum 2, then the scaling job (A-068).
