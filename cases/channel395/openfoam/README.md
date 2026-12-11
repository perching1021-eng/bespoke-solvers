# OpenFOAM baseline (openfoam.com v2xxx)

> These scripts were written without an OpenFOAM installation to test them on. Task T-002 runs them
> for the first time. Fix and simplify freely, and note in the task what changed.

| Script | What |
|---|---|
| `extract_spec.sh` | copies the stock tutorial, builds the mesh, and snapshots every dictionary plus mesh stats into `spec/` (commit that) |
| `run_baseline.sh NP STEPS [TAG]` | fresh copy of the tutorial into `runs/<TAG>-np<NP>/` (gitignored), `endTime` = `STEPS·deltaT`, no field writes, `renumberMesh` **with** the fields (see below), decomposes and runs `pimpleFoam` with pinning; the solver log goes to stdout for the harness |
| `check_initial_order.py CASE` | is `0/U` in the mesh's cell order? (needs `0/Cy` from `postProcess -func writeCellCentres -time 0`) |
| `spec/` | snapshot of the v2606 tutorial dictionaries, `Allrun` and `checkMesh` summary (T-002): the source for the case-facts table in `../README.md` |
| `to_profile.py` | _T-004:_ convert averaged OpenFOAM output → profile CSV contract (`docs/validation-protocol.md` §3) |

Benchmark through the harness (it parses `ExecutionTime` per step and drops warm-up steps):
```bash
python3 bench/run_scaling.py --parser openfoam --np 1,2,4 --repeats 5 --machine <machine> \
  --cmd "cases/channel395/openfoam/run_baseline.sh {np} 200 bench" --slug of-stock-strong --record
```
Environment knobs: `CH395_TUTORIAL` (tutorial path; default finds `periodicPlaneChannel` (v2606 name) or `channel395`), `MPIRUN` (default `mpirun`),
`MPIRUN_FLAGS` (default `--bind-to core --map-by core`; on the hybrid laptop pin to P-cores with `--map-by pe-list=0,1,2,3:ordered`),
`DECOMP_METHOD` (default `simple` = pencils $1\times p_y\times p_z$, the same subdomains as our solver; `scotch` needs OpenFOAM's ThirdParty build).

**The stock `Allrun` scrambles the initial field (T-002).** `0.orig/` lists the fields in blockMesh cell order, and the tutorial's
`renumberMesh -overwrite -constant` renumbers only the mesh. So the stock run starts from a cell-permuted velocity, and `fieldAverage`
averages from $t = 0$. In run record `runs/2026-12-11-aniruddh-t002-of-stock-full`, the forcing gives $\mathrm{Re}_\tau \approx 676$ at $t = 0$–$100$,
286 at $t = 200$–$400$, then 347–355 at $t = 600$–$1000$: a transient of about 600 time units. After it, the run sits at the level a consistently initialised
run reaches within 200 time units (about 348, O-007). So the scramble contaminates short averages, but it does **not** explain pimpleFoam's low $\mathrm{Re}_\tau$.
`run_baseline.sh` uses `renumberMesh -overwrite` (no `-constant`), which renumbers the fields too, so benchmarks time the developed flow.

**Lessons from the previous attempt (`git show c0d11ea:archive/sproj-2026-12/journal.md`):** OpenFOAM v2606 built from source in ~85 min, and only
optional modules (OpenQBMM, VTK post-processing) failed to link. `mapFields` refuses targets whose `0/` fields are non-uniform lists
(reset them to uniform first, see `git show c0d11ea:archive/sproj-2026-12/bench/setup_case.sh`). Timing parsers must drop any step that writes fields.
