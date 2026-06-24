#!/usr/bin/env bash
# ============================================================================
#  IntelliContext — local proxy setup for GitHub Copilot CLI  (Linux)
#
#  Starts the IntelliContext compression proxy and wires Copilot CLI to route
#  through it. Reads all settings from ./intellicontext.env.
#
#  Usage:
#    ./setup-copilot-linux.sh           # start proxy (+ launch Copilot if LAUNCH_COPILOT=1)
#    ./setup-copilot-linux.sh stop      # stop a proxy started by this script
#    ./setup-copilot-linux.sh status    # show proxy health + live savings
# ============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENV_FILE="${INTELLICONTEXT_ENV_FILE:-$SCRIPT_DIR/intellicontext.env}"
PID_FILE="$SCRIPT_DIR/.intellicontext-proxy.pid"
LOG_FILE="$SCRIPT_DIR/.intellicontext-proxy.log"

c_grn=$'\033[32m'; c_red=$'\033[31m'; c_ylw=$'\033[33m'; c_dim=$'\033[2m'; c_rst=$'\033[0m'
say()  { printf "%s\n" "$*"; }
ok()   { printf "%s✔%s %s\n" "$c_grn" "$c_rst" "$*"; }
warn() { printf "%s!%s %s\n" "$c_ylw" "$c_rst" "$*"; }
die()  { printf "%s✘%s %s\n" "$c_red" "$c_rst" "$*" >&2; exit 1; }

[ -f "$ENV_FILE" ] || die "Config not found: $ENV_FILE (copy/edit intellicontext.env)"
set -a; . "$ENV_FILE"; set +a

# ---- resolve the intellicontext command --------------------------------------
if [ -n "${INTELLICONTEXT_VENV:-}" ]; then
  IC="$INTELLICONTEXT_VENV/bin/intellicontext"
  [ -x "$IC" ] || die "No intellicontext in venv: $IC"
else
  IC="$(command -v intellicontext || true)"
  [ -n "$IC" ] || die "intellicontext not on PATH. Set INTELLICONTEXT_VENV in $ENV_FILE, or 'pip install intellicontext-ai'."
fi

PY="$(command -v python3 || command -v python || true)"
HOST="${INTELLICONTEXT_HOST:-127.0.0.1}"
PORT="${INTELLICONTEXT_PORT:-8787}"
BASE="http://$HOST:$PORT"

stop_proxy() {
  if [ -f "$PID_FILE" ] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
    kill "$(cat "$PID_FILE")" && rm -f "$PID_FILE" && ok "Proxy stopped."
  else
    warn "No tracked proxy running."; rm -f "$PID_FILE"
  fi
}

status_proxy() {
  if curl -fsS -m 2 "$BASE/health" >/dev/null 2>&1; then
    ok "Proxy healthy at $BASE"
    curl -fsS -m 3 "$BASE/stats" 2>/dev/null | "$PY" -c '
import sys,json
try: c=json.load(sys.stdin)["summary"]["compression"]
except Exception: sys.exit(0)
print("  requests compressed : %s" % c["requests_compressed"])
print("  tokens removed      : %s" % c["total_tokens_removed"])
print("  avg compression     : %s%%" % round(c["avg_compression_pct"],1))' || true
  else
    warn "Proxy not responding at $BASE"
  fi
}

case "${1:-start}" in
  stop)   stop_proxy;   exit 0 ;;
  status) status_proxy; exit 0 ;;
  start)  : ;;
  *) die "Unknown command: $1 (use start|stop|status)";;
esac

say "${c_dim}IntelliContext: $("$IC" --version 2>/dev/null)${c_rst}"
say "${c_dim}Upstream      : ${OPENAI_TARGET_API_URL:-<unset>}${c_rst}"

# ---- already running? --------------------------------------------------------
if curl -fsS -m 2 "$BASE/health" >/dev/null 2>&1; then
  ok "A proxy is already healthy at $BASE — reusing it."
else
  command -v lsof >/dev/null 2>&1 && lsof -nP -iTCP:"$PORT" -sTCP:LISTEN -t 2>/dev/null \
    | xargs -r kill 2>/dev/null || true
  say "Starting IntelliContext proxy on $BASE ..."
  OPENAI_TARGET_API_URL="${OPENAI_TARGET_API_URL:-}" \
  OPENAI_API_KEY="${OPENAI_API_KEY:-}" \
  INTELLICONTEXT_SKIP_UPSTREAM_CHECK=1 \
  nohup "$IC" proxy --host "$HOST" --port "$PORT" --mode "${INTELLICONTEXT_MODE:-token}" \
       >"$LOG_FILE" 2>&1 &
  echo $! > "$PID_FILE"
  for _ in $(seq 1 30); do
    curl -fsS -m 1 "$BASE/health" >/dev/null 2>&1 && break; sleep 1
  done
  curl -fsS -m 2 "$BASE/health" >/dev/null 2>&1 \
    || { warn "Proxy did not become healthy — see $LOG_FILE"; tail -n 15 "$LOG_FILE"; exit 1; }
  ok "Proxy healthy (pid $(cat "$PID_FILE"), log: $LOG_FILE)"
fi

# ---- wire Copilot CLI --------------------------------------------------------
say ""
if [ "${COPILOT_MODE:-byok}" = "subscription" ]; then
  ok "Copilot subscription mode — launching through IntelliContext (reusing this proxy)."
  say "${c_dim}If you haven't authed yet: $IC copilot-auth login${c_rst}"
  if [ "${LAUNCH_COPILOT:-0}" = "1" ]; then
    exec "$IC" wrap copilot --subscription --no-proxy -- --model "${COPILOT_MODEL:-gpt-4o}"
  else
    say "Run:  $IC wrap copilot --subscription --no-proxy -- --model ${COPILOT_MODEL:-gpt-4o}"
  fi
else
  export OPENAI_BASE_URL="$BASE/v1"
  ok "Copilot BYOK wiring ready. Point Copilot CLI at the proxy with:"
  say "    export OPENAI_BASE_URL=$BASE/v1"
  say "    export OPENAI_API_KEY=<your key>   ${c_dim}# already set from env if provided${c_rst}"
  if [ "${LAUNCH_COPILOT:-0}" = "1" ]; then
    command -v copilot >/dev/null 2>&1 || die "copilot CLI not installed: npm install -g @github/copilot"
    say ""; say "Launching Copilot CLI (model ${COPILOT_MODEL:-gpt-4o}) ..."
    exec copilot --model "${COPILOT_MODEL:-gpt-4o}"
  else
    say ""; say "Then run:  copilot --model ${COPILOT_MODEL:-gpt-4o}"
  fi
fi

say ""
say "${c_dim}Live savings:  ./setup-copilot-linux.sh status   |   stop: ./setup-copilot-linux.sh stop${c_rst}"
