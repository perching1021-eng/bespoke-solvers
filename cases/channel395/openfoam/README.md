# OpenFOAM baseline (openfoam.com v2xxx)

> These scripts were written without an OpenFOAM installation to test them on. Task T-002 runs them
> for the first time. Fix and simplify freely, and note in the task what changed.

| Script | What |
|---|---|
| `extract_spec.sh` | copies the stock tutorial, builds the mesh, and snapshots every dictionary plus mesh stats into `spec/` (commit that) |
| `run_baseline.sh NP STEPS [TAG]` | fresh copy of the tutorial into `runs/<TAG>-np<NP>/` (gitignored), `endTime` = `STEPS·deltaT`, no field writes, `renumberMesh` **with** the fields (see below), decomposes and runs `pimpleFoam` with pinning; the solver log goes to stdout for the harness. **Timing hygiene** (`OF_TIMING_HYGIENE`, default 1 since the external review of 2026-12-13): the `functions` block (the tutorial's `fieldAverage1`, every step) is removed, `runTimeModifiable` is false, and the log is written to `log.pimpleFoam` without `tee`, then printed once the run ends, so the solver is timed alone, as ours is (`-stats`/`-log 1e9`). `OF_TIMING_HYGIENE=0` is the stock tutorial as timed for scorecards v0–v8. The header line states `hygiene=` and `runTimeModifiable=`, and `run_scaling.py` stores `of_hygiene` per run. **Tuned-OpenFOAM screen** (ADR-0004 rule 2): `FOAM_SET` (dictionary edits, `run_accuracy.sh`'s syntax) and `DECOMP_N` (the simple decomposition's `nx ny nz`, or a per-NP map such as `4=2 1 2,2=2 1 1` for a series over several NP) are applied and echoed as `# run_baseline: set ...` / `# run_baseline: decomposition ...` lines |
| `tile_case.py CASE --ax A --az B` | the benchmark sizes (T-018): scales `blockMeshDict` in $x$ and $z$ and tiles the stock turbulent `0/` fields $A\times B$ in blockMesh order, so x4 and x16 start from developed flow (pimpleFoam's pressure iterations depend on it). `run_baseline.sh` calls it when `SIZE` is set. `--self-test` checks the index mapping |
| `check_initial_order.py CASE` | is `0/U` in the mesh's cell order? (needs `0/Cy` from `postProcess -func writeCellCentres -time 0`) |
| `spec/` | snapshot of the v2606 tutorial dictionaries, `Allrun` and `checkMesh` summary (T-002): the source for the case-facts table in `../README.md` |
| `run_accuracy.sh NP TAG [stock-ic]` | long accuracy run (O-007, T-004): the stock case to $t = 3\,T_{half}$ (default 4500), fields written at $T_{half}$, $2T_{half}$, $3T_{half}$ with `fieldAverage` restarting at each write, so the last two writes are the two halves of the averaging window (ADR-0007). Consistent initial field by default; `stock-ic` reproduces the stock scrambled start. Env `DT`, `T_HALF`, `FOAM_SET` (dictionary edits for sensitivity variants, kept in `log.foamSet`), `MESH=NXxNYxNZ` (cells per box instead of the stock 40×50×30, NY even; the stock turbulent initial field is mapped onto it with `mapFields -consistent`; A-011 refinement checks) |
| `to_profile.py CASE --start T0 --times T1 [T2] -o DIR` | averaged OpenFOAM output → profile CSV contract (`docs/validation-protocol.md` §3) with half windows: same centring and folding as our solver; $u_\tau$ from the logged `meanVelocityForce` gradient; also the viscous wall-gradient $u_\tau$ and $\nu_t$ at the wall for reference; `--self-test` (synthetic case with hand-computed answers) |
| `forcing_retau.py LOG [--window W] [--from T0] [--to T1]` | $\mathrm{Re}_\tau$ per time window from the logged forcing gradient: shows transients and the window-to-window spread |

Benchmark through the harness (it parses `ExecutionTime` per step and drops warm-up steps):
```bash
python3 bench/run_scaling.py --parser openfoam --np 1,2,4 --repeats 5 --machine <machine> \
  --cmd "cases/channel395/openfoam/run_baseline.sh {np} 200 bench" --slug of-stock-strong --record
```
Environment knobs: `SIZE` (`stock`, `x4`, `x16` or `AxB`: domain replicated in $x$ and $z$, `bench/eval/spec.json` `performance.sizes`), `CH395_TUTORIAL` (tutorial path; default finds `periodicPlaneChannel` (v2606 name) or `channel395`), `MPIRUN` (default `mpirun`),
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
