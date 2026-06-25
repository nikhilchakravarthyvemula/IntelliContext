# IntelliContext — Local proxy setup

Run IntelliContext as a standalone local proxy. Any OpenAI/Anthropic-compatible
client (incl. the **GitHub Copilot CLI**) points its base URL at the proxy, and
**all** of its traffic is compressed before reaching the upstream LLM.

```
local-proxy/
├── intellicontext.env          # one shared config (port, upstream, key, model)
├── start-proxy-macos.sh        # start | status | stop
├── start-proxy-linux.sh
├── start-proxy-windows.ps1
├── report.py                   # before/after token report (prompts as args)
└── README.md
```

## Configure

Edit `intellicontext.env`. Key fields: `INTELLICONTEXT_HOST` / `INTELLICONTEXT_PORT`,
`INTELLICONTEXT_VENV` (blank = use PATH), `OPENAI_TARGET_API_URL` (upstream **host**,
no `/v1`), `OPENAI_API_KEY`, `COPILOT_MODEL`, `COPILOT_MODE` (`byok`|`subscription`),
`LAUNCH_COPILOT` (`1` to auto-launch Copilot CLI).

## Start / stop

**macOS**
```bash
./start-proxy-macos.sh            # start (+ launch Copilot if LAUNCH_COPILOT=1)
./start-proxy-macos.sh status     # health + live savings
./start-proxy-macos.sh stop
```
**Linux** — `./start-proxy-linux.sh [start|status|stop]`
**Windows** — `.\start-proxy-windows.ps1 [-Command start|status|stop]`

Then point any client at `http://<host>:<port>/v1`, e.g.:
```bash
export OPENAI_BASE_URL=http://127.0.0.1:8787/v1
export OPENAI_API_KEY=<your key>
copilot --model gpt-4o
```

## Before/after report

`report.py` runs each prompt twice against the same endpoint — raw vs. compressed —
and prints the token difference. Prompts are passed at runtime.

```bash
python report.py "Which trace_id has the FATAL error?"
python report.py "summarize errors" "how many INFO rows?"        # multiple prompts
python report.py --context-file ./big_output.json "what failed?" # your own data
python report.py --no-call "explain the dataset"                 # token-only (air-gapped)
```
Run it with the venv python that has IntelliContext installed, e.g.
`../../.venv/bin/python report.py ...`.

## Notes
- Compresses what the agent **reads back** (tool outputs); your prompts are protected.
- HSBC/internal endpoint: set `OPENAI_TARGET_API_URL` to that gateway and **leave
  `INTELLICONTEXT_BACKEND` unset** (`=openai` routes via litellm to public OpenAI).
- **VS Code Copilot _chat_ can't use this** (it ignores base-URL settings). This path
  is for the Copilot **CLI** and any OpenAI/Anthropic-compatible client. For the GUI,
  see `../wrapper/` (Cline/Continue) or `../mcp-server/`.
