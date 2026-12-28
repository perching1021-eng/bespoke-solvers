# counterflow2d: OpenFOAM baseline tools

| File | What it does |
|---|---|
| `extract_spec.sh` | snapshots the three v2606 tutorials into `spec/<variant>/` (light: one `blockMesh` + `checkMesh` each) |
| `spec/` | the snapshots; the reference for every fact in `../README.md` |
| `build_profiled_app.sh WORKDIR` | builds `reactingFoamProf`: v2606's `reactingFoam` with OpenFOAM's own profiling triggers around chemistry, species, energy, momentum and pressure. No other line changes |
| `run_split.sh VARIANT APP OUTDIR [NX NY]` | runs a variant over the full 0.5 s, serial, with tutorial settings. Adds profiling and per-step logs of min/max $T$, $p$, $U$ and of the outlet flow |
| `split_report.py CASE...` | cost split per 0.05 s window (so ignition and the settled flame are separate) and field drift between snapshots |
| `build_dump_app.sh WORKDIR`, `chemDump/` | builds `reactingFoamDump`: the stock solver that logs the time of every chemistry solve and writes the states before and after it at five times, for `chem_check states` (O-028). Meant for TDAC, whose table only exists inside a run |
| `run_level.sh VARIANT OUTDIR NX NY [FILE:ENTRY=VALUE ...]` | one accuracy run (O-022): any mesh, any dictionary change, snapshots every 0.01 s with 12 digits. `TIGHT=1` for linear solvers to round-off level (needed: see `../README.md`), `NP=` ranks, `APP=` another solver. Not for timing |
| `continue_level.sh SRC OUTDIR END [FILE:ENTRY=VALUE ...]` | continues such a run from its last snapshot with other settings |
| `build_balanced_app.sh WORKDIR one-reaction\|any-mechanism`, `balanced/` | builds `reactingFoamBal`: v2606's `reactingFoam`, but the chemistry of a step sees the transport rate it is in balance with, so the settled flame does not depend on the time step |
| `compare_levels.py REF CASE... [--times ...]` | differences between such runs at fixed times: rms and maximum over the range of `REF`, finer fields averaged onto the coarser mesh; also peak $T$, heat release and flame position |

All need the OpenFOAM environment. Runs go to the lab machines' queues, not the laptop.
