# IntelliContext — Copilot proxy setup & before/after report

This folder contains everything to (1) run IntelliContext as a local compression
proxy in front of **GitHub Copilot CLI**, and (2) demonstrate the token savings
with a prompt-driven before/after report.

```
setup/
├── intellicontext.env          # ONE shared config file — edit this first
├── setup-copilot-macos.sh      # start proxy + wire Copilot (macOS)
├── setup-copilot-linux.sh      # start proxy + wire Copilot (Linux)
├── setup-copilot-windows.ps1   # start proxy + wire Copilot (Windows)
└── report.py                   # before/after token report (prompts as args)
```

## 0. Prerequisites

- IntelliContext installed (`pip install intellicontext-ai`, or a local venv —
  point `INTELLICONTEXT_VENV` at it in the env file).
- For Copilot: the Copilot CLI — `npm install -g @github/copilot`.

## 1. Configure

Edit **`intellicontext.env`**. The important fields:

| Variable | What it is |
|---|---|
| `INTELLICONTEXT_HOST` / `INTELLICONTEXT_PORT` | where the local proxy listens |
| `INTELLICONTEXT_VENV` | path to your venv (blank = use `intellicontext` on PATH) |
| `OPENAI_TARGET_API_URL` | upstream LLM **host** (no `/v1`) — Copilot, OpenAI, or an internal gateway |
| `OPENAI_API_KEY` | token for that upstream (BYOK) |
| `COPILOT_MODEL` | model Copilot requests |
| `COPILOT_MODE` | `byok` (use the key above) or `subscription` (use `intellicontext wrap copilot`) |
| `LAUNCH_COPILOT` | `1` to launch Copilot after the proxy is up |

## 2. Start the proxy + wire Copilot

**macOS**
```bash
./setup-copilot-macos.sh            # start (and launch Copilot if LAUNCH_COPILOT=1)
./setup-copilot-macos.sh status     # health + live savings
./setup-copilot-macos.sh stop       # stop
```

**Linux**
```bash
./setup-copilot-linux.sh            # same commands: start | status | stop
```

**Windows (PowerShell)**
```powershell
# if scripts are blocked: Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\setup-copilot-windows.ps1                     # start
.\setup-copilot-windows.ps1 -Command status     # health + live savings
.\setup-copilot-windows.ps1 -Command stop       # stop
```

With `COPILOT_MODE=byok` the script exports `OPENAI_BASE_URL=http://<host>:<port>/v1`
so Copilot CLI (and any OpenAI-compatible client) routes through IntelliContext.
With `COPILOT_MODE=subscription` it uses `intellicontext wrap copilot --subscription`
(run `intellicontext copilot-auth login` once first).

## 3. Show the before/after report

`report.py` runs each prompt twice against the **same** endpoint — once with the
raw context, once compressed — and prints the difference. Prompts are passed at
runtime.

```bash
# single prompt, live calls (uses OPENAI_TARGET_API_URL + OPENAI_API_KEY from env)
python report.py "Which trace_id has the FATAL error?"

# multiple prompts
python report.py "summarize the errors" "how many INFO rows?"

# use your own data as the (compressible) tool output
python report.py --context-file ./big_tool_output.json "what failed and why?"

# token-only, no API calls (air-gapped)
python report.py --no-call "explain the dataset"
```

Example output:

```
━━ Prompt 1/1: Which trace_id has the FATAL error?
                            WITHOUT IntelliContext    WITH IntelliContext     Difference
  Prompt tokens (local)     6,884                     2,552                   -62.9%
  Prompt tokens (provider)  8,660                     4,489                   -48.2%
  Answer                    abc-0084                  abc-0084                match ✓
  Latency                   2.95s                     2.29s
```

Run it with the venv python that has IntelliContext installed, e.g.
`../.venv/bin/python report.py ...`.

## Notes

- The compressible payload is placed in a **tool result** message — IntelliContext
  protects user prompts and compresses what the agent *reads back*.
- For an HSBC/internal endpoint, set `OPENAI_TARGET_API_URL` to that gateway and
  leave `INTELLICONTEXT_BACKEND` unset (setting it to `openai` routes via litellm
  to the public OpenAI host instead of your custom one).
