# Performance model (T-019, ADR-0007)

`project.py` projects step time to $10^3$–$10^5$ ranks for any code that was benchmarked with `--mpicount`:
the compute cost per cell and the per-step communication (messages, bytes, collectives, all-to-alls) are **measured**,
and the network ($\alpha$, $\beta$, ranks per node) is **assumed** from `bench/eval/spec.json` until O-002.
The formulas are in the module docstring and `docs/performance-methodology.md` §5 and §8. `python3 bench/model/project.py --self-test`.
T-019 extends this (e.g. overlap, topology) and validates it against cluster runs when they exist.
