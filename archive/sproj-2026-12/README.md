# archive/sproj-2026-12: the previous attempt (reference only)

Aniruddh's first attempt at this project (`~/sproj` on his laptop, 2026-12-06 … 12-11): Claude Code working solo with him as reviewer.
It is kept here **verbatim** as a mine of facts, scripts and history. It is **not** instructions for this repo: `CLAUDE.old.md` is the
old operating manual and does not apply. Large and generated files (≈2 GB of OpenFOAM case data, builds, run outputs) were not kept.
The papers stay on the laptop (`~/sproj/papers/`, gitignored), not in git: only their README is archived here.

## What was salvaged, and where it went
| From | To | Status |
|---|---|---|
| `channel395/src`, `tests`, `tools` (the solver, M1–M5) | `solvers/channel395/` (CMake + ctest) | 38 test runs pass on a second toolchain; turbulent run reproduced |
| `channel395/data/mkm395/` (DNS) | `cases/channel395/reference/data/` | checksums verified |
| `notes/08` (solver design) | `docs/design/channel395-v0.md`, ADR-0006 candidate | |
| `notes/07` (what pimpleFoam computes) + `reading-guide/` | `kb/solvers/openfoam.md` (T-006) | from v2606 source; to re-verify |
| `results/*/summary.*` (M4 accuracy, M5 speed, bandwidth) | `docs/reports/salvaged-2026-12-11.md` | strong leads, not CLAIMABLE yet |
| machine facts, bandwidth, pinning recipe, OpenFOAM build notes | `bench/machines/aniruddh-laptop.md` | |
| tutorial rename, scotch stub, mapFields pitfall | `cases/channel395/openfoam/*` and README | scripts updated |
| token-budget rules for the OpenFOAM source | `CLAUDE.md` | |
| old mpicount extras (more wrappers, coverage check, start-up-cancelling diff) | task O-008 (code still here in `bench/mpicount/`) | to port |
| A16 second half (error must shrink under mesh refinement) | task O-009 (spec proposal) | |
| FP32 / mixed precision idea (Aniruddh) | task O-010 | later |

## Files here
- `journal.md`: dated lab notebook, with every measurement and bug found. `00-assumptions-and-open-questions.md`: A1–A19, Q1–Q13
  (questions for Prof. Konduri; Q4–Q10 were parked). `meeting-prep-2026-12-11.md`, `draft-message-to-prof.md`: prof-facing history.
- `notes/00-06`: background primer, solver, parallel, roofline, scaling method, 10k-core model, optimisation levers. Learning
  material for later phases. `notes/07`, `notes/08`: as salvaged above.
- `bench/`: the old benchmark kit (OpenFOAM build/env scripts, `setup_case.sh` for refined meshes, `run_strong.sh`, `run_c395.sh`,
  `m5_series.sh`/`m5_report.py`, `parse_logs.py`, `mpicount/`, `async-paper/` reproduction of Donzis & Aditya 2014).
- `results/`: the summaries behind the salvaged report.
