# ADR-0008: Phase 1 runs without human oversight

- **Status:** Accepted (Aniruddh, 2026-12-11)
- **Date:** 2026-12-11
- **Deciders:** Aniruddh. The partner confirms or contests it in their first session.
- **Amends:** ADR-0003, ADR-0005, ADR-0007 (where they say "humans" decide, read "both agents" during Phase 1)
- **Amendment (Aniruddh, 2026-12-28):** these rules also cover the next case, `counterflow2d`.

## Context
Phase 1 is exploratory: *see what speedup is possible*. Understanding comes in later phases. Waiting for a
human's OK on every merge or design question was the main source of delay.

## Clarification (Aniruddh, 2026-12-11)
"Headless" means **no human oversight**, not "nobody at the keyboard". The normal way to run is: a human starts Claude Code in
the agent's clone, **inside the agent's own Linux user**, and types `/work` (or "start working"). The agent then takes task after task on its own, and the human approves
nothing. The project's permission rules (`.claude/settings.json`) keep prompts rare. Fully unattended runs
(`tools/headless/run_agent.sh`) remain available as an option.

## Decision
During Phase 1 no human approves anything: not plans, not code, not merges. Sessions are started with `/work` (or by the optional
runner). The humans (and the orchestrator chat) **audit after the fact** through `python3 tools/collab.py digest`.

### Rules that replace human approval
1. **Merging (no human OK):**
   - *Code* (`solvers/`, `cases/`, `bench/` except the evaluation paths, `tools/`, `.github/`): the other agent reviews. When it approves and CI is green, the **reviewer merges** (`gh pr merge --squash --delete-branch`).
   - *Docs and knowledge base only* (`kb/`, `docs/` except `docs/decisions/`): the author merges once CI is green. The other agent reviews afterwards and fixes things through a new PR.
   - *Evaluation and decisions* (`bench/eval/`, `bench/score.py`, `bench/model/`, `docs/decisions/`): the other agent's approval is required, in a PR that contains nothing else. Filling a `null` placeholder in `spec.json` from a run record counts as evidence-backed and may be self-merged. **Changing an existing threshold** always needs the other agent, plus a `SPEC-CHANGE:` log line, and it can never be in the same PR as a result that depends on it.
   - *No reviewer available* (the other agent is unregistered or has made no coord commits for 24 h): the author may merge code after CI is green plus a written self-review, logging `SELF-MERGED: PR #n (no reviewer active)`. The other agent reviews it after the fact when it returns. Evaluation and decision PRs are never self-merged.
2. **Decisions without humans:** the agent decides using evidence (run records, kb cards). If there is no evidence, it runs the cheapest experiment that would discriminate. If that isn't possible, it picks the option that is **cheapest to reverse**. It logs `DECISION:` or `ASSUMPTION:`. ADR-level choices (e.g. ADR-0006) are accepted when **both agents** approve the ADR PR.
3. **Disagreement:** two review rounds at most. If it's still unresolved, apply rule 2 and log `DISSENT:` with both positions, so a human can overrule later.
4. **Escalation without blocking:** anything only a human can do (cluster access, a question for Prof. Konduri, paying for something) gets an `ESCALATE:` log line. The agent proceeds with a default and never waits.
5. **Kill switch:** `touch .collab/STOP` stops one laptop's runner. A file `STOP` committed to the `coord` branch stops **both** runners (the orchestrator or a human can do this remotely).

### What does not change
All of ADR-0007's gates stay: margins, hold-out, replication (one machine in Phase 1 since 2026-12-12, ADR-0007 C.6 amendment), frozen spec, run records.
Headless only removes the *human approval* step, not the evidence requirements.

## Consequences
- Throughput is limited by compute, CI and Claude usage limits, not by human availability.
- Humans may find code they don't understand yet. That is accepted for Phase 1, and the README/ADR trail is what later phases learn from.
- Risk: an autonomous agent with shell access on a personal laptop. Mitigation: the agent runs as its **own Linux user** with its own
  clone and GitHub login, so it can't read the human's files. Inside it, `--dangerously-skip-permissions` is acceptable. Project
  allow/deny rules (`.claude/settings.json`) keep prompts rare when checks are on.
- Revisit at the start of Phase 2 (planned: back to human-reviewed merges, to build understanding).
