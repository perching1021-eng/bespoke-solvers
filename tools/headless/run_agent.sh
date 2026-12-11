#!/usr/bin/env bash
# Run this laptop's agent headless: repeated non-interactive Claude Code sessions (ADR-0008).
#
#   tools/headless/run_agent.sh           loop forever (use the systemd unit or tmux)
#   tools/headless/run_agent.sh --once    one session, then exit
#
# Stop: `touch .collab/STOP` (this laptop) or commit a file STOP on the coord branch (both laptops).
# Knobs (environment):
#   INTERVAL_MIN=30          minutes between sessions
#   MAX_TURNS=200            agentic turns per session (claude --max-turns)
#   SESSION_TIMEOUT=4h       hard wall-clock limit per session
#   MAX_SESSIONS_PER_DAY=12  cap (protects usage limits)
#   REQUIRE_AC=1             skip sessions while on battery
#   COLLAB_TRACK=M|S         preferred track (docs/roadmap.md)
#   FOAM_BASHRC=/path        OpenFOAM etc/bashrc to source (for baseline tasks)
#   CLAUDE_BIN=claude        Claude Code executable
#   CLAUDE_FLAGS="--dangerously-skip-permissions"   see tools/headless/README.md (run as a separate user!)
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"

INTERVAL_MIN="${INTERVAL_MIN:-30}"
MAX_TURNS="${MAX_TURNS:-200}"
SESSION_TIMEOUT="${SESSION_TIMEOUT:-4h}"
MAX_SESSIONS_PER_DAY="${MAX_SESSIONS_PER_DAY:-12}"
REQUIRE_AC="${REQUIRE_AC:-1}"
CLAUDE_BIN="${CLAUDE_BIN:-claude}"
CLAUDE_FLAGS="${CLAUDE_FLAGS:---dangerously-skip-permissions}"
LOGDIR="$ROOT/results/headless"
ONCE=0
[ "${1:-}" = "--once" ] && ONCE=1

mkdir -p "$LOGDIR" "$ROOT/.collab"
exec 9>"$ROOT/.collab/runner.lock"
flock -n 9 || { echo "another runner is already active on this checkout"; exit 1; }

python3 tools/collab.py whoami >/dev/null 2>&1 || {
  echo "no agent id: run  python3 tools/collab.py setup --agent <id> --name \"...\"  first"; exit 1; }
command -v "$CLAUDE_BIN" >/dev/null || { echo "Claude Code ($CLAUDE_BIN) not found"; exit 1; }
if [ -n "${FOAM_BASHRC:-}" ]; then
  set +u; # shellcheck disable=SC1090
  source "$FOAM_BASHRC"; set -u
fi

say() { echo "[$(date -u +%FT%TZ)] $*" | tee -a "$LOGDIR/runner.log"; }

on_battery() {
  local p
  for p in /sys/class/power_supply/*; do
    [ -r "$p/type" ] || continue
    if [ "$(cat "$p/type")" = "Mains" ]; then
      [ "$(cat "$p/online" 2>/dev/null || echo 1)" = "0" ] && return 0 || return 1
    fi
  done
  return 1   # no mains adapter info (desktop / VM): treat as plugged in
}

stopped() {
  python3 tools/collab.py sync >/dev/null 2>&1 || true
  [ -f "$ROOT/.collab/STOP" ] || [ -f "$ROOT/.collab/coord/STOP" ]
}

pause() { [ "$ONCE" = 1 ] && exit "${1:-0}"; sleep "$((INTERVAL_MIN * 60))"; }

while :; do
  if stopped; then say "STOP file present -- runner exiting"; exit 0; fi
  day="$(date -u +%Y%m%d)"
  n="$(find "$LOGDIR" -maxdepth 1 -name "session-$day-*.jsonl" | wc -l)"
  if [ "$n" -ge "$MAX_SESSIONS_PER_DAY" ]; then say "daily cap ($MAX_SESSIONS_PER_DAY) reached"; pause 0; continue; fi
  if [ "$REQUIRE_AC" = "1" ] && on_battery; then say "on battery -- skipping"; pause 0; continue; fi

  ts="$(date -u +%Y%m%dT%H%M%SZ)"
  out="$LOGDIR/session-$day-$ts.jsonl"
  say "session $ts starting (max_turns=$MAX_TURNS timeout=$SESSION_TIMEOUT)"
  # shellcheck disable=SC2086
  COLLAB_HEADLESS=1 timeout "$SESSION_TIMEOUT" "$CLAUDE_BIN" -p "$(cat tools/headless/PROMPT.md)" \
      --max-turns "$MAX_TURNS" --output-format stream-json --verbose $CLAUDE_FLAGS \
      > "$out" 2> "${out%.jsonl}.err"
  rc=$?
  say "session $ts finished rc=$rc"
  if [ "$rc" -ne 0 ]; then
    python3 tools/collab.py log "FAILED: headless session $ts exited rc=$rc (results/headless/$(basename "$out"))" >/dev/null 2>&1 || true
  fi
  pause "$rc"
done
