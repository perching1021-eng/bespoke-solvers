# Knowledge base

This is the "abstract and generalise" half of the project. Solvers get studied and distilled into
techniques, and the techniques eventually become a playbook.

| Path | What |
|---|---|
| [solvers/](solvers/README.md) | one survey per open-source solver or library (`solvers/TEMPLATE.md`) |
| [techniques/](techniques/README.md) | one card per technique or anti-pattern (`techniques/TEMPLATE.md`), indexed by category |
| [playbook.md](playbook.md) | (grows over the phases) the procedure for going from a problem to a bespoke solver |

Rules: separate **verified** (read in code, with a file pointer and commit, or measured) from **claimed**
(paper or README). Clone sources into `results/src/` (gitignored); never vendor them. Use the `/survey` skill.
