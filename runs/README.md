# Run records

One directory per benchmark or validation run, created with
`python3 tools/collab.py run add <dir> --slug <what>` (bench/run_scaling.py does it for you with `--record`).
Each contains `record.json` (machine-readable, schema in docs/performance-methodology.md section 6)
and `notes.md` (what you were testing, what you concluded). Raw outputs stay in `results/` (gitignored).
