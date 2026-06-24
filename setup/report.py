#!/usr/bin/env python3
"""
IntelliContext before/after report.

Runs each prompt twice against the SAME LLM endpoint:
  - WITHOUT IntelliContext : the full, raw context is sent.
  - WITH    IntelliContext : the context is compressed first (intellicontext.compress).
Then prints the token / answer / latency difference in the terminal.

The prompts are passed as arguments at runtime.

Usage:
    python report.py "Which trace_id has the FATAL error?"
    python report.py "summarize the errors" "how many INFO rows?"      # multiple prompts
    python report.py --context-file ./big_tool_output.json "what failed?"
    python report.py --no-call "explain the data"     # token-only, no API calls (air-gapped)

Config comes from setup/intellicontext.env (OPENAI_TARGET_API_URL, OPENAI_API_KEY,
REPORT_MODEL, REPORT_ROWS) unless overridden by flags.
"""
from __future__ import annotations
import argparse, json, os, sys, time, urllib.request, urllib.error
from pathlib import Path

# ---- colors -----------------------------------------------------------------
def _supports_color() -> bool:
    return sys.stdout.isatty() and os.environ.get("NO_COLOR") is None
C = {"g":"\033[32m","r":"\033[31m","y":"\033[33m","b":"\033[1m","d":"\033[2m","c":"\033[36m","x":"\033[0m"}
if not _supports_color():
    C = {k: "" for k in C}

def die(msg: str) -> "None":
    print(f"{C['r']}error:{C['x']} {msg}", file=sys.stderr); sys.exit(1)

# ---- env file ---------------------------------------------------------------
def load_env(path: Path) -> dict:
    cfg = {}
    if path.is_file():
        for line in path.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                cfg[k.strip()] = v.strip()
    return cfg

# ---- sample context (used when no --context-file given) ---------------------
def sample_context(rows: int) -> str:
    fatal = max(1, rows * 7 // 10)  # put the FATAL ~70% through
    data = [{
        "id": i, "ts": "2026-06-24T10:%02d:00Z" % (i % 60),
        "level": "ERROR" if i == fatal else "INFO",
        "service": "payments-api", "region": "us-east-1",
        "message": "FATAL: connection pool exhausted" if i == fatal else "request handled",
        "latency_ms": 12 + i, "trace_id": "abc-%04d" % i,
    } for i in range(rows)]
    return json.dumps(data)

# ---- build a conversation whose bulky part is a TOOL RESULT (compressible) ---
def build_messages(context: str, prompt: str) -> list:
    return [
        {"role": "system", "content": "You are a precise data/log analysis assistant."},
        {"role": "user", "content": "Analyze the dataset returned by the tool."},
        {"role": "assistant", "content": "",
         "tool_calls": [{"id": "call_1", "type": "function",
                         "function": {"name": "load_data", "arguments": "{}"}}]},
        {"role": "tool", "tool_call_id": "call_1", "content": context},
        {"role": "user", "content": prompt},
    ]

TOOLS = [{"type": "function", "function": {
    "name": "load_data", "description": "load the dataset under analysis",
    "parameters": {"type": "object", "properties": {}}}}]

# ---- one chat call ----------------------------------------------------------
def call_llm(base_host: str, key: str, model: str, messages: list, timeout: int = 90) -> dict:
    url = base_host.rstrip("/") + "/v1/chat/completions"
    body = json.dumps({"model": model, "messages": messages, "tools": TOOLS,
                       "max_tokens": 60}).encode()
    req = urllib.request.Request(url, data=body, method="POST", headers={
        "Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as r:
        resp = json.load(r)
    dt = time.time() - t0
    msg = resp.get("choices", [{}])[0].get("message", {})
    answer = (msg.get("content") or "").strip()
    if not answer and msg.get("tool_calls"):
        answer = "[tool_call] " + msg["tool_calls"][0]["function"]["name"]
    return {"answer": answer, "prompt_tokens": resp.get("usage", {}).get("prompt_tokens"),
            "latency": dt}

# ---- pretty row -------------------------------------------------------------
def row(label, without, with_, diff=""):
    print(f"  {label:<26}{C['r']}{str(without):<26}{C['x']}{C['g']}{str(with_):<24}{C['x']}{C['y']}{diff}{C['x']}")

def main() -> None:
    ap = argparse.ArgumentParser(description="IntelliContext before/after report")
    ap.add_argument("prompts", nargs="+", help="one or more prompts to test")
    ap.add_argument("--context-file", help="file whose contents become the (compressible) tool output")
    ap.add_argument("--rows", type=int, help="rows in the auto-generated sample context")
    ap.add_argument("--model", help="model name (default from env REPORT_MODEL)")
    ap.add_argument("--env", default=str(Path(__file__).with_name("intellicontext.env")),
                    help="path to intellicontext.env")
    ap.add_argument("--no-call", action="store_true", help="token-only; do not call the LLM")
    args = ap.parse_args()

    try:
        from intellicontext import compress
    except Exception as e:  # noqa: BLE001
        die(f"cannot import intellicontext ({e}). Run with the venv python that has it installed.")

    cfg = load_env(Path(args.env))
    model = args.model or cfg.get("REPORT_MODEL") or cfg.get("COPILOT_MODEL") or "gpt-4o"
    rows = args.rows or int(cfg.get("REPORT_ROWS") or 120)
    host = os.environ.get("OPENAI_TARGET_API_URL") or cfg.get("OPENAI_TARGET_API_URL", "")
    key = os.environ.get("OPENAI_API_KEY") or cfg.get("OPENAI_API_KEY", "")

    if args.context_file:
        context = Path(args.context_file).read_text()
        ctx_desc = f"{args.context_file} ({len(context):,} chars)"
    else:
        context = sample_context(rows)
        ctx_desc = f"generated sample · {rows} rows ({len(context):,} chars)"

    do_call = not args.no_call
    if do_call and (not host or not key):
        print(f"{C['y']}note:{C['x']} no endpoint/key in env — showing token-only report "
              f"(set OPENAI_TARGET_API_URL + OPENAI_API_KEY for live calls).\n")
        do_call = False

    print(f"{C['b']}IntelliContext — before/after report{C['x']}")
    print(f"{C['d']}model: {model}   endpoint: {host or '(none — token-only)'}   context: {ctx_desc}{C['x']}")

    tot_before = tot_after = 0
    for n, prompt in enumerate(args.prompts, 1):
        messages = build_messages(context, prompt)
        res = compress(messages, model=model)
        before, after = res.tokens_before, res.tokens_after
        saved_pct = (before - after) / before * 100 if before else 0
        tot_before += before; tot_after += after

        print(f"\n{C['c']}━━ Prompt {n}/{len(args.prompts)}:{C['x']} {C['b']}{prompt}{C['x']}")
        print(f"  {'':<26}{C['r']}{'WITHOUT IntelliContext':<26}{C['x']}{C['g']}{'WITH IntelliContext':<24}{C['x']}{C['y']}Difference{C['x']}")
        row("Prompt tokens (local)", f"{before:,}", f"{after:,}", f"-{saved_pct:.1f}%")
        print(f"  {C['d']}transforms: {', '.join(res.transforms_applied)}{C['x']}")

        if do_call:
            try:
                w  = call_llm(host, key, model, messages)            # without
                wc = call_llm(host, key, model, res.messages)        # with
                pt_diff = ""
                if w["prompt_tokens"] and wc["prompt_tokens"]:
                    d = (w["prompt_tokens"] - wc["prompt_tokens"]) / w["prompt_tokens"] * 100
                    pt_diff = f"-{d:.1f}%"
                row("Prompt tokens (provider)", f"{w['prompt_tokens']}", f"{wc['prompt_tokens']}", pt_diff)
                match = "match ✓" if w["answer"] == wc["answer"] else "differ"
                row("Answer", w["answer"][:24] or "—", wc["answer"][:22] or "—", match)
                row("Latency", f"{w['latency']:.2f}s", f"{wc['latency']:.2f}s")
            except urllib.error.HTTPError as e:
                print(f"  {C['y']}live call skipped (HTTP {e.code}): {e.read().decode()[:120]}{C['x']}")
            except Exception as e:  # noqa: BLE001
                print(f"  {C['y']}live call skipped: {e}{C['x']}")

    # ---- summary -----------------------------------------------------------
    tot_saved = (tot_before - tot_after) / tot_before * 100 if tot_before else 0
    print(f"\n{C['b']}Summary across {len(args.prompts)} prompt(s):{C['x']} "
          f"{C['r']}{tot_before:,}{C['x']} → {C['g']}{tot_after:,}{C['x']} tokens "
          f"({C['y']}{tot_saved:.1f}% fewer input tokens with IntelliContext{C['x']})")

if __name__ == "__main__":
    main()
