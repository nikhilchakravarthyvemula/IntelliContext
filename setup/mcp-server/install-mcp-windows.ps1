<#
==============================================================================
  IntelliContext MCP - install into a VS Code workspace  (Windows)

  Generates <workspace>\.vscode\mcp.json pointing at the IntelliContext MCP
  server, and installs <workspace>\.github\copilot-instructions.md so the agent
  prefers the token-saving tools.

  Usage:
    .\install-mcp-windows.ps1 [-Workspace C:\path\to\repo]
  If scripts are blocked: Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
==============================================================================
#>
param([string]$Workspace)

$ErrorActionPreference = 'Stop'
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$EnvFile   = if ($env:INTELLICONTEXT_ENV_FILE) { $env:INTELLICONTEXT_ENV_FILE } else { Join-Path $ScriptDir 'intellicontext.env' }
function Ok($m){ Write-Host "[OK] $m" -ForegroundColor Green }
function Die($m){ Write-Host "[X] $m" -ForegroundColor Red; exit 1 }
if (-not (Test-Path $EnvFile)) { Die "Config not found: $EnvFile" }

$cfg = @{}
Get-Content $EnvFile | ForEach-Object {
  $l = $_.Trim()
  if ($l -and -not $l.StartsWith('#') -and $l.Contains('=')) { $k,$v = $l.Split('=',2); $cfg[$k.Trim()] = $v.Trim() }
}
function Cfg($k,$d=''){ if ($cfg.ContainsKey($k) -and $cfg[$k]) { $cfg[$k] } else { $d } }

$venv = Cfg 'INTELLICONTEXT_VENV'
if ($venv) {
  $IC = Join-Path $venv 'Scripts\intellicontext.exe'
  if (-not (Test-Path $IC)) { Die "No intellicontext in venv: $IC" }
} else {
  $c = Get-Command intellicontext -ErrorAction SilentlyContinue
  if (-not $c) { Die "intellicontext not on PATH (set INTELLICONTEXT_VENV)." }
  $IC = $c.Source
}

$ws = if ($Workspace) { $Workspace } elseif (Cfg 'TARGET_WORKSPACE') { Cfg 'TARGET_WORKSPACE' } else { (Get-Location).Path }
if (-not (Test-Path $ws)) { Die "Workspace not found: $ws" }
$read  = Cfg 'INTELLICONTEXT_MCP_READ' 'on'
$proxy = Cfg 'INTELLICONTEXT_PROXY_URL' 'http://127.0.0.1:8787'

New-Item -ItemType Directory -Force -Path (Join-Path $ws '.vscode') | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $ws '.github') | Out-Null

# ---- .vscode\mcp.json (JSON needs backslashes escaped in the command path) ---
$cmdEscaped = $IC -replace '\\','\\'
$mcp = @"
{
  "servers": {
    "intellicontext": {
      "type": "stdio",
      "command": "$cmdEscaped",
      "args": ["mcp", "serve"],
      "env": {
        "INTELLICONTEXT_MCP_READ": "$read",
        "INTELLICONTEXT_PROXY_URL": "$proxy"
      }
    }
  }
}
"@
$mcpPath = Join-Path $ws '.vscode\mcp.json'
$mcp | Set-Content -Encoding utf8 $mcpPath
Ok "Wrote $mcpPath  (command: $IC)"

# ---- .github\copilot-instructions.md ----------------------------------------
$instr = Join-Path $ws '.github\copilot-instructions.md'
$src   = Join-Path $ScriptDir 'copilot-instructions.md'
if ((Test-Path $instr) -and (Select-String -Path $instr -Pattern 'intellicontext:instructions' -Quiet)) {
  Ok "Instructions already present in $instr (left as-is)."
} elseif (Test-Path $instr) {
  "`n`n" | Add-Content $instr; Get-Content $src | Add-Content $instr
  Ok "Appended IntelliContext guidance to existing $instr"
} else {
  Copy-Item $src $instr
  Ok "Wrote $instr"
}

Write-Host ""
Write-Host "Next:" -ForegroundColor DarkGray
Write-Host "  1. Open $ws in VS Code."
Write-Host "  2. Open Copilot Chat -> Agent mode -> confirm the 'intellicontext' MCP server is listed."
Write-Host "  3. (Optional) also configure Claude Code automatically:  $IC mcp install"
