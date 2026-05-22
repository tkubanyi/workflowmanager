# Expose local REM portal (port 8000) to the internet via Cloudflare quick tunnel.
# Requires: app running on http://127.0.0.1:8000

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$BinDir = Join-Path $ProjectRoot "tools"
$Cloudflared = Join-Path $BinDir "cloudflared.exe"

if (-not (Test-Path $Cloudflared)) {
    Write-Host "Downloading cloudflared..."
    New-Item -ItemType Directory -Force -Path $BinDir | Out-Null
    $url = "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe"
    Invoke-WebRequest -Uri $url -OutFile $Cloudflared -UseBasicParsing
}

try {
    $null = Invoke-WebRequest -Uri "http://127.0.0.1:8000/health" -UseBasicParsing -TimeoutSec 2
} catch {
    Write-Host "Starting app on port 8000..."
    Start-Process -FilePath "python" -ArgumentList "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000" -WorkingDirectory $ProjectRoot -WindowStyle Hidden
    Start-Sleep -Seconds 3
}

Write-Host ""
Write-Host "Public URL will appear below (trycloudflare.com). Share that link for external access."
Write-Host "Press Ctrl+C to stop the tunnel."
Write-Host ""
& $Cloudflared tunnel --url http://127.0.0.1:8000
