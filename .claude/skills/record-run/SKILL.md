---
name: record-run
description: Run and record a benchmark or validation experiment so every performance/accuracy number is reproducible. Use whenever you measure timing, scaling, bandwidth, or accuracy against DNS, or before quoting any number.
---

Follow docs/performance-methodology.md. Checklist:

1. **Clean state**: commit your code first. The record stores `git describe --dirty`, and dirty runs are flagged.
2. **State the question** in one sentence, e.g. "Does halo overlap reduce step time at 8 ranks?" It goes into `notes.md`.
3. **Run with the harness**, never by hand:
   `python3 bench/run_scaling.py --cmd "<command with {np} and {threads}>" --np 1,2,4,8 --repeats 5 --machine <machine-file-stem> --slug <name> --record`
   For OpenFOAM add `--parser openfoam`. For our solver the default parser reads `run.json`.
   Add `--mpicount` (build once: `make -C bench/mpicount`) so the record carries the MPI traffic per step. For a
   latency-exposure run, repeat with `--mpicount --inject-us 20`. Use `--cells N` if the code doesn't report its size.
4. Check that the noise (max/min spread) is below the effect you are measuring. If not, add repeats or pin better.
5. Fill in `notes.md` in the record directory: the question, the setup diff vs the previous run, the result, the conclusion, and what's next.
   (`--record` pushes it via `collab.py run add`; if you added notes afterwards, run `collab.py run add <dir> --slug <same>` again.)
6. Validation runs: `python3 cases/channel395/validate/compare.py ... --out <dir>` and record `<dir>` the same way.
7. `collab.py log "<one-line result> (runs/<name>)"`. If it matters to the other agent, message them.
8. **Speedup claims** go through `python3 bench/score.py --manifest <m.json>` (ADR-0007). Quote a speedup only when it
   prints CLAIMABLE. Otherwise report the reasons it gives, not the number.
