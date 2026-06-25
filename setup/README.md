# IntelliContext — setup

Three ways to put IntelliContext in front of your tools. Pick by how your client
connects.

```
setup/
├── local-proxy/    standalone proxy; point any OpenAI/Anthropic client at it
├── wrapper/        `intellicontext wrap <agent>` — one command, auto-wires the agent
└── mcp-server/     MCP tools for clients that can't be proxied (VS Code Copilot chat)
```

## Which one do I use?

| Your client | Use | Savings |
|---|---|---|
| Copilot **CLI**, or any OpenAI/Anthropic-compatible app | `local-proxy/` or `wrapper/` | full, transparent (≈48–63%) |
| Claude Code / Codex / Aider (CLI agents) | `wrapper/` | full, transparent |
| **Cline / Continue** (VS Code GUI extensions) | `wrapper/` (`AGENT=cline`/`continue`) | full, transparent |
| **VS Code Copilot _chat_ / agent sidebar** | `mcp-server/` | partial, opt-in (tools only) |

Key fact: the **VS Code Copilot chat sidebar cannot be proxied or wrapped** — it
ignores base-URL/proxy settings. The only IntelliContext integration it accepts is
the **MCP server**, which provides on-demand compress/read tools (not transparent
compression). For deterministic whole-traffic savings in VS Code, use a wrappable
extension (**Cline/Continue**) or the **Copilot CLI**.

## Each folder is self-contained

Every folder has its own `intellicontext.env`, OS scripts (macOS / Linux / Windows),
and a `README.md` with step-by-step instructions.

- **[local-proxy/](local-proxy/README.md)** — `start-proxy-*` + `report.py` (before/after demo)
- **[wrapper/](wrapper/README.md)** — `wrap-*` driven by an `AGENT` setting
- **[mcp-server/](mcp-server/README.md)** — `install-mcp-*` writes `.vscode/mcp.json` + agent instructions

## Common config

All three read an `intellicontext.env` with these recurring fields:
`INTELLICONTEXT_VENV` (path to the install, blank = PATH), `INTELLICONTEXT_PORT`,
`OPENAI_TARGET_API_URL` (upstream host, no `/v1`), `OPENAI_API_KEY`.

For an HSBC/internal LLM, set `OPENAI_TARGET_API_URL` to the approved gateway and
**leave `INTELLICONTEXT_BACKEND` unset** (setting it to `openai` routes through
litellm to the public OpenAI host instead of your custom one).
