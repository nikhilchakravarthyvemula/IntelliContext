#!/usr/bin/env bash
# ============================================================================
#  IntelliContext WRAPPER — macOS
#  Starts the proxy and launches/configures the agent named in intellicontext.env
#  via `intellicontext wrap <agent>`, so all its traffic is compressed.
#
#  Usage:  ./wrap-macos.sh
# ============================================================================
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENV_FILE="${INTELLICONTEXT_ENV_FILE:-$SCRIPT_DIR/intellicontext.env}"

c_grn=$'\033[32m'; c_red=$'\033[31m'; c_dim=$'\033[2m'; c_rst=$'\033[0m'
ok()  { printf "%s✔%s %s\n" "$c_grn" "$c_rst" "$*"; }
die() { printf "%s✘%s %s\n" "$c_red" "$c_rst" "$*" >&2; exit 1; }

[ -f "$ENV_FILE" ] || die "Config not found: $ENV_FILE"
set -a; . "$ENV_FILE"; set +a

if [ -n "${INTELLICONTEXT_VENV:-}" ]; then
  IC="$INTELLICONTEXT_VENV/bin/intellicontext"; [ -x "$IC" ] || die "No intellicontext in venv: $IC"
else
  IC="$(command -v intellicontext || true)"; [ -n "$IC" ] || die "intellicontext not on PATH (set INTELLICONTEXT_VENV)."
fi

AGENT="${AGENT:-copilot}"
export OPENAI_TARGET_API_URL="${OPENAI_TARGET_API_URL:-}"
export OPENAI_API_KEY="${OPENAI_API_KEY:-}"
export INTELLICONTEXT_SKIP_UPSTREAM_CHECK=1

printf "%sIntelliContext %s — wrapping '%s'%s\n" "$c_dim" "$("$IC" --version 2>/dev/null)" "$AGENT" "$c_rst"

case "$AGENT" in
  cline|continue|cursor)
    # IDE extensions: wrap starts the proxy and prints/injects the config to paste.
    ok "Configuring VS Code/IDE extension '$AGENT' (proxy on port ${INTELLICONTEXT_PORT:-8787})."
    exec "$IC" wrap "$AGENT" --port "${INTELLICONTEXT_PORT:-8787}"
    ;;
  *)
    # CLI agents: launch through the proxy.
    ok "Launching CLI agent '$AGENT' through the proxy."
    # shellcheck disable=SC2086
    exec "$IC" wrap "$AGENT" --port "${INTELLICONTEXT_PORT:-8787}" -- \
         ${MODEL:+--model "$MODEL"} ${EXTRA_ARGS:-}
    ;;
esac
