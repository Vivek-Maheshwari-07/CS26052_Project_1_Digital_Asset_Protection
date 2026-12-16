<#
Start the whole app on this computer and print a public HTTPS address (Cloudflare quick tunnel: free, no account, no card).

  powershell -ExecutionPolicy Bypass -File deploy\tunnel\start.ps1          start (first run builds the images)
  powershell -ExecutionPolicy Bypass -File deploy\tunnel\start.ps1 -Stop    stop everything (data is kept)

The address changes every time the stack starts. Keep this computer on and awake while people use it.
Needs Docker Desktop running and backend\.env (copy backend\.env.example).
#>
param([switch]$Stop)
$ErrorActionPreference = "Stop"
$repo = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Set-Location $repo
$compose = @("compose", "-f", "docker-compose.tunnel.yml")

if ($Stop) { & docker @compose down; exit 0 }
if (-not (Test-Path "backend\.env")) { throw "backend\.env is missing. Copy backend\.env.example to backend\.env first." }
& docker info *> $null
if ($LASTEXITCODE -ne 0) { throw "Docker is not running. Start Docker Desktop and wait for 'Engine running'." }

# A strong login-signing secret for this public run, kept in a git-ignored file so restarts do not log everyone out.
$secretFile = Join-Path $PSScriptRoot ".jwt_secret"
if (-not (Test-Path $secretFile)) {
    $bytes = New-Object byte[] 32
    [System.Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
    [System.IO.File]::WriteAllText($secretFile, ([System.BitConverter]::ToString($bytes) -replace "-", "").ToLower())
}
$env:TUNNEL_JWT_SECRET = (Get-Content $secretFile -Raw).Trim()
Remove-Item Env:PUBLIC_BASE_URL -ErrorAction SilentlyContinue

Write-Host "Starting (the first run builds the images: 10 to 20 minutes) ..."
& docker @compose up -d --build
if ($LASTEXITCODE -ne 0) { throw "docker compose up failed" }

Write-Host "Waiting for the public address ..."
$url = $null
for ($i = 0; $i -lt 40 -and -not $url; $i++) {
    Start-Sleep -Seconds 3
    $log = (& docker @compose logs tunnel 2>&1) -join "`n"
    if ($log -match "https://[a-z0-9-]+\.trycloudflare\.com") { $url = $Matches[0] }
}
if (-not $url) { throw "No tunnel address found. Run: docker compose -f docker-compose.tunnel.yml logs tunnel" }

# The backend puts this address in certificates and verify links, so restart it with the real one.
$env:PUBLIC_BASE_URL = $url
& docker @compose up -d backend
for ($i = 0; $i -lt 60; $i++) {
    try { if ((Invoke-WebRequest -UseBasicParsing "$url/health" -TimeoutSec 5).StatusCode -eq 200) { break } } catch { Start-Sleep -Seconds 3 }
}
Write-Host ""
Write-Host "Public address: $url" -ForegroundColor Green
Write-Host "Health check  : $url/health"
Write-Host "Stop with     : powershell -ExecutionPolicy Bypass -File deploy\tunnel\start.ps1 -Stop"
