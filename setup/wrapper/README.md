# IntelliContext — Wrapper setup

`intellicontext wrap <agent>` is the one-command path: it starts the proxy,
sets the right environment, and launches (or configures) the agent so **all its
traffic is compressed** — no manual base-URL wiring.

```
wrapper/
├── intellicontext.env     # which agent + model + upstream
├── wrap-macos.sh
├── wrap-linux.sh
├── wrap-windows.ps1
└── README.md
```

## Configure

Edit `intellicontext.env`:

| Variable | Meaning |
|---|---|
| `INTELLICONTEXT_VENV` | path to the venv (blank = `intellicontext` on PATH) |
| `INTELLICONTEXT_PORT` | proxy port the wrapper starts/uses |
| `AGENT` | which agent to wrap (see list below) |
| `MODEL` | model to request (CLI agents only) |
| `OPENAI_TARGET_API_URL` / `OPENAI_API_KEY` | upstream host (no `/v1`) + key |
| `EXTRA_ARGS` | extra args passed to the agent after `--` |

**Supported `AGENT` values**

| Kind | Values | What `wrap` does |
|---|---|---|
| CLI agents | `claude` `copilot` `codex` `aider` `goose` `opencode` `openhands` `vibe` | launches the CLI **through** the proxy |
| IDE extensions | `cline` `continue` `cursor` | starts the proxy and prints/injects the extension config |

## Run

**macOS**   `./wrap-macos.sh`
**Linux**   `./wrap-linux.sh`
**Windows** `.\wrap-windows.ps1`

Examples by `AGENT`:
- `AGENT=copilot` → runs `intellicontext wrap copilot -- --model <MODEL>` (Copilot CLI through the proxy)
- `AGENT=claude`  → runs Claude Code through the proxy
- `AGENT=cline`   → starts the proxy and prints the Base URL to paste into the **Cline** VS Code extension

## Notes
- **VS Code Copilot _chat_ cannot be wrapped** — it ignores proxy settings. Use
  `AGENT=copilot` (the Copilot **CLI**, runs in the integrated terminal) or
  `AGENT=cline` / `continue` for a GUI sidebar with compression.
- For an HSBC/internal endpoint, set `OPENAI_TARGET_API_URL` to that gateway and
  **leave `INTELLICONTEXT_BACKEND` unset** (`=openai` routes via litellm to the
  public OpenAI host instead).
- This is the same proxy as `../local-proxy/` — `wrap` just automates starting it
  and wiring the agent for you.
