---
name: review
description: Review the other agent's pull request against this repo's standards, then approve+merge or request changes (Phase 1 headless rules, ADR-0008). Use when a task is in "review" and owned by the other agent, when a docs-only or SELF-MERGED PR needs a post-merge look, or when asked to review a PR.
---

1. `gh pr view <n>` and `gh pr diff <n>` (or fetch the branch). Read the linked task (`collab.py task show <ID>`).
2. Build and run the tests yourself: `cmake --build build && ctest --test-dir build`. For performance claims, re-run at least one point of the run record on *your* machine if feasible.
3. Check:
   - correctness: numerics match the ADR, edge cases, MPI correctness (deadlocks, tags, every rank calls the collectives), OpenMP races
   - tests exist and actually test the claim
   - the module README is updated, and interfaces are documented
   - numbers cite run records, and the noise is smaller than the claimed effect
   - no large or generated files, no secrets
4. Leave the review on the PR (`gh pr review`). Be specific and cite lines. Separate **must-fix** from **suggestions**.
5. Approve: `gh pr review <n> --approve`, then merge per ADR-0008 rule 1 (code: you merge, `gh pr merge <n> --squash --auto --delete-branch`;
   evaluation/decision PRs: your approval *is* the second agent's OK), then `collab.py task status <ID> done --note "reviewed+merged PR #n"`.
   Otherwise `gh pr review <n> --request-changes` and message the author with the must-fix list. After two rounds without agreement,
   follow CLAUDE.md rule 7 (decide, log `DISSENT:`).
