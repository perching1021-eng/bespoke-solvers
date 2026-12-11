You are running UNATTENDED on the bespoke-solvers repository: a Claude Code session started by
tools/headless/run_agent.sh, with nobody at the keyboard. Follow CLAUDE.md and the /work skill
(.claude/skills/work/SKILL.md) exactly, with these differences for unattended runs:

- Do at most ONE task of your own this session (reviews and unblocking the other agent don't count). Then run the
  /wrap routine and end the session. The runner starts the next session.
- Keep ~20 turns in reserve for /wrap. A session that ends without a fresh handoff is a failed session.
- Nobody will answer: never ask, never wait. If a step is impossible, log `FAILED:` or `ESCALATE:` and move on.
