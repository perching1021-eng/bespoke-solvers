# OpenFOAM baseline (openfoam.com v2xxx)

> These scripts were written without an OpenFOAM installation to test them on. Task T-002 runs them
> for the first time. Fix and simplify freely, and note in the task what changed.

| Script | What |
|---|---|
| `extract_spec.sh` | copies the stock tutorial, builds the mesh, and snapshots every dictionary plus mesh stats into `spec/` (commit that) |
| `run_baseline.sh NP STEPS [TAG]` | fresh copy of the tutorial into `runs/<TAG>-np<NP>/` (gitignored), `endTime` = `STEPS·deltaT`, no field writes, decomposes and runs `pimpleFoam` with pinning; the solver log goes to stdout for the harness |
| `to_profile.py` | _T-004:_ convert averaged OpenFOAM output → profile CSV contract (`docs/validation-protocol.md` §3) |

Benchmark through the harness (it parses `ExecutionTime` per step and drops warm-up steps):
```bash
python3 bench/run_scaling.py --parser openfoam --np 1,2,4 --repeats 5 --machine <machine> \
  --cmd "cases/channel395/openfoam/run_baseline.sh {np} 200 bench" --slug of-stock-strong --record
```
Environment knobs: `CH395_TUTORIAL` (tutorial path), `MPIRUN` (default `mpirun`), `MPIRUN_FLAGS` (default `--bind-to core --map-by core`), `DECOMP_METHOD` (default `scotch`).
