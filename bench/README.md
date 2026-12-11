# bench/

| Path | What |
|---|---|
| `run_scaling.py` | the harness: rank and thread sweeps × repeats → `results/bench/<stamp>-<slug>/record/{record.json, notes.md, scaling.png}`; `--record` pushes it to `coord` |
| `machines/` | one file per machine (`TEMPLATE.md`): topology, bandwidth, pinning recipe, noise level, software versions |
| `model/` | performance model for projecting to $10^4$–$10^5$ cores (T-019) |

Examples (more in `docs/performance-methodology.md` and the `/record-run` skill):
```bash
# memory bandwidth vs ranks, P-cores only (adjust the cpu-set to your topology)
python3 bench/run_scaling.py --machine aniruddh-laptop --slug triad-p --np 1,2,4 --repeats 5 \
  --cmd "mpirun -np {np} --bind-to core --cpu-set 0,2,4,6 build/ch395 --mode triad --out {out}" --record
# OpenFOAM strong scaling
python3 bench/run_scaling.py --parser openfoam --machine aniruddh-laptop --slug of-stock-strong --np 1,2,4 \
  --cmd "cases/channel395/openfoam/run_baseline.sh {np} 200 bench" --record
```
