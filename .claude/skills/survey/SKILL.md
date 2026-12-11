---
name: survey
description: Study an open-source solver or library and turn it into a kb/solvers survey plus kb/techniques cards. Use when working on any survey task or when the user asks how some code does something.
---

Goal: extract **reusable, generalisable techniques** with evidence. A summary of the README is not the goal.

1. Copy `kb/solvers/TEMPLATE.md` to `kb/solvers/<name>.md`. Clone the code into `results/src/<name>` (gitignored); never vendor it into the repo.
2. Read the paper or docs for the design, then **trace one time step through the code**. Record file and function pointers with the commit hash.
3. For each trick (data layout, solver choice, communication pattern, kernel fusion, precomputation, etc.), make or extend a card from `kb/techniques/TEMPLATE.md`. Name the conditions under which it applies, so it generalises beyond this code. Anti-patterns are worth cards too.
4. Distinguish **verified** (you read the code or ran it) from **claimed** (paper or README). Mark which is which.
5. If you can build and run it on our case or a similar one, do so and make a run record. A measured number beats a quoted one.
6. Update the tables in `kb/solvers/README.md` and `kb/techniques/README.md`. Open a PR (docs-only PRs can be reviewed lightly).
