# IntelliContext — MCP server setup

For clients that **can't be put behind the proxy** — notably **VS Code Copilot
agentic chat** — the MCP server is the only way to connect IntelliContext. It
exposes compression as *tools the agent can call*.

```
mcp-server/
├── intellicontext.env          # MCP config (read tool on, proxy url, target workspace)
├── mcp.json                    # VS Code .vscode/mcp.json template
├── copilot-instructions.md     # agent instruction (step 3) — prefer the tools
├── install-mcp-macos.sh
├── install-mcp-linux.sh
├── install-mcp-windows.ps1
└── README.md
```

## How it works

The MCP server is **not** in the request path — it doesn't auto-compress traffic.
It registers tools the agent may call:

| Tool | Purpose |
|---|---|
| `intellicontext_read` | read a file via IntelliContext — first read full+cached, re-reads of the unchanged file return a ~20-token marker (**on by default in this build**) |
| `intellicontext_compress` | compress a blob the agent passes in (JSON/logs/output) → compressed text + hash |
| `intellicontext_retrieve` | get the original back by hash (CCR) |
| `intellicontext_stats` | session savings |

## What it can — and cannot — compress

- ✅ Files the agent reads via `intellicontext_read` instead of the built-in read
- ✅ Large output the agent explicitly sends to `intellicontext_compress`
- ❌ Your typed prompts, the conversation history, and anything Copilot gathers
  with its **own** tools (`@workspace`, codebase search, built-in read) — that
  never passes through MCP.

## How much to expect

- **Per blob, when a tool is used:** same as the proxy — JSON/logs ~60–90%;
  re-reading an unchanged file → ~20 tokens (>95% on the re-read).
- **Overall with Copilot chat:** modest and opt-in. You cannot force Copilot to
  prefer these tools, and its automatic context never goes through them. Treat
  this as a partial win, not the deterministic 48–63% the proxy delivers.

> For deterministic, whole-traffic compression use `../local-proxy/` or
> `../wrapper/` with a wrappable client (Cline/Continue or the Copilot CLI).

## Setup

**1. Enable the read tool** — already on by default in this build; the generated
`mcp.json` also sets `INTELLICONTEXT_MCP_READ=on` explicitly so it works on older
builds too.

**2. Install into your VS Code workspace**

macOS / Linux:
```bash
./install-mcp-macos.sh   /path/to/your/repo     # or omit path to use the current dir
./install-mcp-linux.sh   /path/to/your/repo
```
Windows:
```powershell
.\install-mcp-windows.ps1 -Workspace C:\path\to\your\repo
```

This writes:
- `<workspace>/.vscode/mcp.json` → registers the `intellicontext` MCP server
- `<workspace>/.github/copilot-instructions.md` → **step 3**: tells the agent to
  prefer `intellicontext_read` / `intellicontext_compress`

**3. The agent instruction (step 3)** is `copilot-instructions.md`. It is the lever
that makes Copilot actually *use* the tools — VS Code Copilot reads
`.github/copilot-instructions.md` automatically. (For Claude Code, the same text
works as `CLAUDE.md`/`AGENTS.md`; for Continue it goes in the system message.)

**4. Use it** — open the workspace in VS Code → Copilot Chat → **Agent mode** →
confirm `intellicontext` is listed under MCP tools. Check savings any time with the
`intellicontext_stats` tool.

## Manual alternative (no script)

Paste `mcp.json` into `<workspace>/.vscode/mcp.json` and replace
`__INTELLICONTEXT_CMD__` with the output of `which intellicontext`
(or the venv path, e.g. `/path/.venv/bin/intellicontext`). Copy
`copilot-instructions.md` to `<workspace>/.github/copilot-instructions.md`.
