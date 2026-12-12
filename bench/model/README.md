# Performance model (T-019, ADR-0007)

Both models project the step time to $10^3$–$10^5$ ranks for a code benchmarked with `--mpicount`.
- **Measured:** the compute cost per cell and the per-step communication (messages, bytes, collectives, all-to-alls).
- **Assumed:** the network ($\alpha$, $\beta$, ranks per node), from `bench/eval/spec.json` until O-002.

Everything either model prints is PROJECTED.

| file | model | used when |
|---|---|---|
| `geometry.py` | Communication from the subdomain geometry. Halo bytes and messages come from the code's exchange plan (`planes`) or from a per-face constant fitted on the records (`per_face`). All-to-all partners and bytes come from the process grid, with $(P-1)/P$ off-rank. The process grid is autotuned within each code's limits (x-pencils: $p_y \le N_y$). Strong scaling solves the **same physical problem** for both codes. | spec `codes.<code>.geometry` is set and the manifest's `comm` records are labelled by size (score.py §4) |
| `project.py` | Power laws: halo bytes $\propto n^e$, all-to-all partners $\sqrt{p}$, $p-1$ or none; strong scaling at equal cells. | otherwise (fallback) |

**Why the geometry model exists.** The power-law model understated our solver's network bytes about 4x at $10^5$ ranks
([`docs/reports/scaling-model.md`](../../docs/reports/scaling-model.md) §7):
- our x-pencils span the whole $N_x$, so they get thin as the domain grows;
- the laptop's 2×2 grid has only 1/2 of each transpose off-rank;
- a rank that is its own periodic neighbour sends through MPI, which mpicount counts.

**Calibration check.** `score.py` prints the model against the measured bytes and messages at every calibration size. If a code's
exchange plan changes, that check shows it: update `geometry.halo` in the spec.

**Interface.** The formulas are in each module's docstring and in `docs/performance-methodology.md` §5 and §8.
- `geometry.calibrate(geom, entries, sizes, load)` then `geometry.project(cal, spec, code, x_lat)`;
- `project.calib_from_record(rec)` then `project.project(calibs, spec, code, x_lat)`.

**Self-tests:** `python3 bench/model/geometry.py --self-test` and `python3 bench/model/project.py --self-test`.

**Next:** validate both models against cluster runs (O-002), then add overlap and topology if the cluster data asks for them.
