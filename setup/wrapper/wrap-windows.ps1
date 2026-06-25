<#
==============================================================================
  IntelliContext WRAPPER - Windows
  Starts the proxy and launches/configures the agent named in intellicontext.env
  via `intellicontext wrap <agent>`, so all its traffic is compressed.

  Usage:  .\wrap-windows.ps1
  If scripts are blocked: Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
==============================================================================
#>
$ErrorActionPreference = 'Stop'
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$EnvFile   = if ($env:INTELLICONTEXT_ENV_FILE) { $env:INTELLICONTEXT_ENV_FILE } else { Join-Path $ScriptDir 'intellicontext.env' }
if (-not (Test-Path $EnvFile)) { Write-Host "[X] Config not found: $EnvFile" -ForegroundColor Red; exit 1 }

$cfg = @{}
Get-Content $EnvFile | ForEach-Object {
  $l = $_.Trim()
  if ($l -and -not $l.StartsWith('#') -and $l.Contains('=')) { $k,$v = $l.Split('=',2); $cfg[$k.Trim()] = $v.Trim() }
}
function Cfg($k,$d=''){ if ($cfg.ContainsKey($k) -and $cfg[$k]) { $cfg[$k] } else { $d } }

$venv = Cfg 'INTELLICONTEXT_VENV'
if ($venv) {
  $IC = Join-Path $venv 'Scripts\intellicontext.exe'
  if (-not (Test-Path $IC)) { Write-Host "[X] No intellicontext in venv: $IC" -ForegroundColor Red; exit 1 }
} else {
  $c = Get-Command intellicontext -ErrorAction SilentlyContinue
  if (-not $c) { Write-Host "[X] intellicontext not on PATH (set INTELLICONTEXT_VENV)." -ForegroundColor Red; exit 1 }
  $IC = $c.Source
}

$agent = Cfg 'AGENT' 'copilot'
$port  = Cfg 'INTELLICONTEXT_PORT' '8787'
$model = Cfg 'MODEL' 'gpt-4o'
$env:OPENAI_TARGET_API_URL = Cfg 'OPENAI_TARGET_API_URL'
$env:OPENAI_API_KEY        = Cfg 'OPENAI_API_KEY'
$env:INTELLICONTEXT_SKIP_UPSTREAM_CHECK = '1'

Write-Host ("IntelliContext " + (& $IC --version 2>$null) + " - wrapping '$agent'") -ForegroundColor DarkGray

if ($agent -in @('cline','continue','cursor')) {
  Write-Host "[OK] Configuring VS Code/IDE extension '$agent' (proxy on port $port)." -ForegroundColor Green
  & $IC wrap $agent --port $port
} else {
  Write-Host "[OK] Launching CLI agent '$agent' through the proxy." -ForegroundColor Green
  $extra = Cfg 'EXTRA_ARGS'
  $passthru = @('--')
  if ($model) { $passthru += @('--model', $model) }
  if ($extra) { $passthru += $extra.Split(' ') }
  & $IC wrap $agent --port $port @passthru
}
