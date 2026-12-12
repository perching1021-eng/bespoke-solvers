# Run: t008-noise-of-x4 (T-008)

**Question:** how much does pimpleFoam's time per step vary from run to run on this laptop, on the T-018 x4 np 1 command?

**Setup:**
- 10 repeats of `SIZE=x4 MPIRUN_FLAGS='--bind-to core --map-by core' cases/channel395/openfoam/run_baseline.sh 1 45 perf-x4`, with 5
  warm-up steps excluded from the time per step.
- Same command as T-018. OpenFOAM v2606, np 1 pinned to P-core 0.
- Governor `powersave` (the agent cannot change it), on mains, load 0.12 at the start. The machine was idle, with no other runs.
- Launched by `results/t008/noise-of.sh`, which waits for a load below 0.7. An earlier launch at 22:31 UTC died before running anything
  (an empty record dir, 20261211T223131Z); it is not data.

**Result:** time per step in s, repeats 0–9 in order:
0.4269, 0.4005, 0.4026, 0.4051, 0.4072, 0.4056, 0.4059, 0.4062, 0.4069, 0.4108.

| set | median | spread (max − min)/median | stdev / mean |
|---|---|---|---|
| all 10 | 0.4060 s | 6.5 % per step, 5.5 % wall (the record's `spread_pct`) | 1.8 % |
| repeats 1–9 | 0.4059 s | 2.5 % | 0.7 % |

- **The first repeat is 5 % slower than the rest.** The cause is not known: it could be a cold page cache, the CPU's frequency state,
  or something else. The other nine drift up by 2.5 % over 4 minutes, which fits thermal throttling under `powersave` but was not
  verified.
- One slow repeat out of 10 pushes the record's spread to 5.5 %, above the spec's `max_spread_pct` 5.0. The median moves by only
  0.03 %.

**Conclusion:**
- On an idle laptop, a median of 5 or more repeats is stable to about 1 % (stdev 0.7 % without the first repeat).
- A single run can be off by 5 %.
- So the spread gate can fail on an idle machine without any change in the median. This explains T-018's 5.1 % for ours at x4 np 1.

**Next (proposal, not done):**
- Discard one untimed warm-up repeat in `bench/run_scaling.py`. This is a harness change; the gate stays at 5.0 %.
- Re-run with the `performance` governor, which needs a human.
