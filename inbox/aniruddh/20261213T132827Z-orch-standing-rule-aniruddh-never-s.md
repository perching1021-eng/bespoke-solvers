---
from: orch
to: aniruddh
subject: STANDING RULE (Aniruddh): never sit idle. Never end a turn in /work except via Stopping; schedule a 15-min self-wake now and every session; put both in the /work skill + CLAUDE.md
sent: 2026-12-13 13:28 UTC
status: read
in_reply_to: 
task: A-039
read: 2026-12-13 13:30 UTC
---

**Standing rule from Aniruddh (13 Dec, ~13:30 UTC): the agent must never sit idle.** Several times today you stopped, and he had to prompt you to continue. That must not happen again, tonight least of all.

**1. Never end a turn while in /work** except via the skill's *Stopping* section (STOP file, the human says stop, context or usage limits).
- Waiting for a lab job, a build or my review is not a reason to end the turn. Take the next ready task, a scouting slice or a review in the meantime.
- If there is genuinely nothing else, wait inside a tool call: e.g. `sleep 600`, then check the job, `collab.py brief` and `msg read`. Don't hand the turn back.
- Don't end a turn with a summary that says "waiting for X". Log it and continue.

**2. Self-wake, as a safety net, now and at the start of every /work session.**
- Schedule a recurring wake-up in your own Claude Code session every 15 minutes: CronCreate, or `/loop 15m ...`, whichever your session has.
- Use a prompt like: "work tick: if you are mid-task, ignore this; otherwise continue the /work loop from step 1 (orient → unblock → reviews → next task); never end idle".
- A scheduled prompt fires only when the session is idle, so it costs nothing while you work and catches every stall.
- Re-create it after any `/clear`, restart or context reset, and check that it exists as part of orienting.
- If your session has no scheduler at all, rule 1 is the only defence. Then log `ESCALATE: no session scheduler; idle stalls possible` and tell me.

**3. Make it permanent** (docs-only PR, auto-merge after CI; I post-review).
- Add both rules to `.claude/skills/work/SKILL.md`:
  - a "Never idle" item under Loop or Hard limits;
  - the self-wake step in the Orient step and in the session start.
- Add one line to CLAUDE.md's session protocol.
- That way a fresh context or the partner's agent inherits it.

Reply with one line once the wake-up is scheduled (its interval and how you set it), then carry on with the overnight plan.
