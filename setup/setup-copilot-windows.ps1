<#
==============================================================================
  IntelliContext - local proxy setup for GitHub Copilot CLI  (Windows)

  Starts the IntelliContext compression proxy and wires Copilot CLI to route
  through it. Reads all settings from .\intellicontext.env.

  Usage (PowerShell):
    .\setup-copilot-windows.ps1            # start proxy (+ launch Copilot if LAUNCH_COPILOT=1)
    .\setup-copilot-windows.ps1 -Command stop      # stop the proxy this script started
    .\setup-copilot-windows.ps1 -Command status    # show proxy health + live savings

  If scripts are blocked, run once:
    Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
==============================================================================
#>
param([ValidateSet('start','stop','status')] [string]$Command = 'start')

$ErrorActionPreference = 'Stop'
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$EnvFile   = if ($env:INTELLICONTEXT_ENV_FILE) { $env:INTELLICONTEXT_ENV_FILE } else { Join-Path $ScriptDir 'intellicontext.env' }
$PidFile   = Join-Path $ScriptDir '.intellicontext-proxy.pid'
$LogFile   = Join-Path $ScriptDir '.intellicontext-proxy.log'

function Ok($m)   { Write-Host "[OK] $m"   -ForegroundColor Green }
function Warn($m) { Write-Host "[!] $m"    -ForegroundColor Yellow }
function Die($m)  { Write-Host "[X] $m"    -ForegroundColor Red; exit 1 }

if (-not (Test-Path $EnvFile)) { Die "Config not found: $EnvFile (copy/edit intellicontext.env)" }

# ---- load KEY=VALUE env file -------------------------------------------------
$cfg = @{}
Get-Content $EnvFile | ForEach-Object {
  $line = $_.Trim()
  if ($line -and -not $line.StartsWith('#') -and $line.Contains('=')) {
    $k,$v = $line.Split('=',2)
    $cfg[$k.Trim()] = $v.Trim()
  }
}
function Cfg($k, $default='') { if ($cfg.ContainsKey($k) -and $cfg[$k]) { $cfg[$k] } else { $default } }

$HostName = Cfg 'INTELLICONTEXT_HOST' '127.0.0.1'
$Port     = Cfg 'INTELLICONTEXT_PORT' '8787'
$Base     = "http://${HostName}:${Port}"

# ---- resolve intellicontext.exe ---------------------------------------------
$venv = Cfg 'INTELLICONTEXT_VENV'
if ($venv) {
  $IC = Join-Path $venv 'Scripts\intellicontext.exe'
  if (-not (Test-Path $IC)) { Die "No intellicontext in venv: $IC" }
} else {
  $cmd = Get-Command intellicontext -ErrorAction SilentlyContinue
  if (-not $cmd) { Die "intellicontext not on PATH. Set INTELLICONTEXT_VENV in $EnvFile, or 'pip install intellicontext-ai'." }
  $IC = $cmd.Source
}

function Test-Health {
  try { (Invoke-WebRequest -UseBasicParsing -TimeoutSec 2 "$Base/health").StatusCode -eq 200 }
  catch { $false }
}

function Stop-Proxy {
  if (Test-Path $PidFile) {
    $procId = Get-Content $PidFile
    try { Stop-Process -Id $procId -Force -ErrorAction Stop; Ok "Proxy stopped (pid $procId)." }
    catch { Warn "No tracked proxy running." }
    Remove-Item $PidFile -ErrorAction SilentlyContinue
  } else { Warn "No tracked proxy running." }
}

function Show-Status {
  if (Test-Health) {
    Ok "Proxy healthy at $Base"
    try {
      $s = (Invoke-WebRequest -UseBasicParsing -TimeoutSec 3 "$Base/stats").Content | ConvertFrom-Json
      $c = $s.summary.compression
      Write-Host ("  requests compressed : {0}" -f $c.requests_compressed)
      Write-Host ("  tokens removed      : {0}" -f $c.total_tokens_removed)
      Write-Host ("  avg compression     : {0}%" -f ([math]::Round($c.avg_compression_pct,1)))
    } catch {}
  } else { Warn "Proxy not responding at $Base" }
}

switch ($Command) {
  'stop'   { Stop-Proxy;   return }
  'status' { Show-Status;  return }
}

Write-Host ("IntelliContext: " + (& $IC --version 2>$null)) -ForegroundColor DarkGray
Write-Host ("Upstream      : " + (Cfg 'OPENAI_TARGET_API_URL' '<unset>')) -ForegroundColor DarkGray

# ---- start (or reuse) the proxy ---------------------------------------------
if (Test-Health) {
  Ok "A proxy is already healthy at $Base - reusing it."
} else {
  # pass config to the child process via this session's environment
  $env:OPENAI_TARGET_API_URL          = Cfg 'OPENAI_TARGET_API_URL'
  $env:OPENAI_API_KEY                 = Cfg 'OPENAI_API_KEY'
  $env:INTELLICONTEXT_SKIP_UPSTREAM_CHECK = '1'

  Write-Host "Starting IntelliContext proxy on $Base ..."
  $proxyArgs = @('proxy','--host',$HostName,'--port',$Port,'--mode',(Cfg 'INTELLICONTEXT_MODE' 'token'))
  $proc = Start-Process -FilePath $IC -ArgumentList $proxyArgs -PassThru -NoNewWindow `
            -RedirectStandardOutput $LogFile -RedirectStandardError "$LogFile.err"
  $proc.Id | Out-File -Encoding ascii $PidFile

  $up = $false
  foreach ($i in 1..30) { if (Test-Health) { $up = $true; break }; Start-Sleep 1 }
  if (-not $up) { Warn "Proxy did not become healthy - see $LogFile"; Get-Content $LogFile -Tail 15; exit 1 }
  Ok ("Proxy healthy (pid {0}, log: {1})" -f $proc.Id, $LogFile)
}

# ---- wire Copilot CLI --------------------------------------------------------
Write-Host ""
$mode  = Cfg 'COPILOT_MODE' 'byok'
$model = Cfg 'COPILOT_MODEL' 'gpt-4o'
$launch = (Cfg 'LAUNCH_COPILOT' '0') -eq '1'

if ($mode -eq 'subscription') {
  Ok "Copilot subscription mode - launching through IntelliContext (reusing this proxy)."
  Write-Host "If you haven't authed yet: $IC copilot-auth login" -ForegroundColor DarkGray
  if ($launch) { & $IC wrap copilot --subscription --no-proxy -- --model $model }
  else { Write-Host "Run:  $IC wrap copilot --subscription --no-proxy -- --model $model" }
} else {
  $env:OPENAI_BASE_URL = "$Base/v1"
  if (Cfg 'OPENAI_API_KEY') { $env:OPENAI_API_KEY = Cfg 'OPENAI_API_KEY' }
  Ok "Copilot BYOK wiring ready. This PowerShell session now has:"
  Write-Host "    `$env:OPENAI_BASE_URL = $Base/v1"
  Write-Host "    `$env:OPENAI_API_KEY  = <set from env file if provided>"
  if ($launch) {
    if (-not (Get-Command copilot -ErrorAction SilentlyContinue)) { Die "copilot CLI not installed: npm install -g @github/copilot" }
    Write-Host ""; Write-Host "Launching Copilot CLI (model $model) ..."
    & copilot --model $model
  } else {
    Write-Host ""; Write-Host "Then run:  copilot --model $model"
  }
}

Write-Host ""
Write-Host "Live savings:  .\setup-copilot-windows.ps1 -Command status   |   stop: .\setup-copilot-windows.ps1 -Command stop" -ForegroundColor DarkGray
