#!/usr/bin/env bash
# ============================================================================
#  IntelliContext MCP — install into a VS Code workspace  (macOS)
#
#  Generates <workspace>/.vscode/mcp.json pointing at the IntelliContext MCP
#  server, and installs <workspace>/.github/copilot-instructions.md so the agent
#  prefers the token-saving tools.
#
#  Usage:
#    ./install-mcp-macos.sh [WORKSPACE_DIR]      # default: TARGET_WORKSPACE or .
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

WS="${1:-${TARGET_WORKSPACE:-$(pwd)}}"
[ -d "$WS" ] || die "Workspace not found: $WS"
READ="${INTELLICONTEXT_MCP_READ:-on}"
PROXY="${INTELLICONTEXT_PROXY_URL:-http://127.0.0.1:8787}"

mkdir -p "$WS/.vscode" "$WS/.github"

# ---- .vscode/mcp.json from template -----------------------------------------
sed -e "s#__INTELLICONTEXT_CMD__#$IC#g" \
    -e "s#\"INTELLICONTEXT_MCP_READ\": \"on\"#\"INTELLICONTEXT_MCP_READ\": \"$READ\"#" \
    -e "s#http://127.0.0.1:8787#$PROXY#" \
    "$SCRIPT_DIR/mcp.json" | grep -v '"\$comment"' > "$WS/.vscode/mcp.json"
ok "Wrote $WS/.vscode/mcp.json  (command: $IC)"

# ---- .github/copilot-instructions.md ----------------------------------------
INSTR="$WS/.github/copilot-instructions.md"
if [ -f "$INSTR" ] && grep -q "intellicontext:instructions" "$INSTR"; then
  ok "Instructions already present in $INSTR (left as-is)."
elif [ -f "$INSTR" ]; then
  printf "\n\n" >> "$INSTR"; cat "$SCRIPT_DIR/copilot-instructions.md" >> "$INSTR"
  ok "Appended IntelliContext guidance to existing $INSTR"
else
  cp "$SCRIPT_DIR/copilot-instructions.md" "$INSTR"
  ok "Wrote $INSTR"
fi

printf "%s\n" ""
printf "%sNext:%s\n" "$c_dim" "$c_rst"
printf "  1. Open %s in VS Code.\n" "$WS"
printf "  2. Open Copilot Chat → Agent mode → confirm the 'intellicontext' MCP server is listed.\n"
printf "  3. (Optional) also configure Claude Code automatically:  %s mcp install\n" "$IC"
