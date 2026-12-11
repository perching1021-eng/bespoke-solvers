## Question
Does the stock OpenFOAM v2606 `periodicPlaneChannel` (= channel395) tutorial run as shipped, how long does it take here, and what does it
actually compute: initial field and forcing history? (T-002 DoD: one full baseline run with wall time and log.)

## Setup
Fresh copy of `$FOAM_TUTORIALS/incompressible/pimpleFoam/LES/periodicPlaneChannel`, `./Allrun` unchanged: blockMesh, `renumberMesh -overwrite -constant`,
checkMesh, `decomposePar` (simple 1x2x2), `pimpleFoam` on 4 ranks (runParallel, no pinning), reconstructPar, postChannel. OpenFOAM v2606 Opt, system OpenMPI 5.
Dictionaries: `cases/channel395/openfoam/spec/` (commit 42c9d66).

## Result
- Runs as shipped: `Allrun` rc 0, **269 s wall** in total; pimpleFoam `ExecutionTime` 242 s for 5000 steps (48.4 ms/step after step 5).
  **Not a benchmark:** the machine was busy (loadavg 1-2.7) and the ranks were not pinned.
- **The initial velocity is cell-scrambled.** `0.orig/U` is in blockMesh order. `renumberMesh -overwrite -constant` renumbers the mesh only
  (`log.renumberMesh`: "Create mesh for time = constant", read fields 0.00015 s; `0/U.gz` is byte-identical to `0.orig`). On the renumbered mesh
  the mean u is flat at about 0.11, and 0.109 even in the wall row (`initial_order_stock.txt`). At step 1, uncorrected Ubar = 0.1109 (held: 0.1335) and the
  forcing gradient is 0.113, about 1800x the steady $u_\tau^2/\delta$. With `renumberMesh -overwrite` (no `-constant`) the fields are renumbered too
  (`initial_order_fixed.txt`: developed profile on the renumbered mesh).
- Forcing history ($u_\tau = \sqrt{\bar G\,\delta}$; `forcing.csv` has every step):

| t | 0-100 | 100-200 | 200-400 | 400-600 | 600-800 | 800-1000 | 500-1000 |
|---|---|---|---|---|---|---|---|
| Re_tau | 676 | 302 | 286 | 326 | 355 | 347 | 352 |

  So the flow partly relaminarises after the scramble and is still recovering at the end ($t = 1000$, about 7 eddy turnovers). `fieldAverage` has no
  `timeStart`, so the tutorial's averages (and `graphs-1000/`, from postChannel) include the whole transient.

## Conclusion
The stock tutorial's statistics are those of a re-transition from a scrambled field, not of developed turbulence. This very likely explains the previous
attempt's Re_tau 344.9 (13% low). Confirming that is **O-007**, which should define the accuracy baseline as: renumber the fields consistently (or don't renumber),
run past the transient, and average only after it. Earlier "same initial field" comparisons with our solver were not like-for-like: `foam_to_raw.py` reads
`0.orig` in blockMesh order, which is the developed field.

## Next
O-007: correctly ordered initial field, long run, averaging after the transient; then T-004 (to_profile.py + error table with the same $u_\tau$ definition).
