param(
    [string]$HostAddress = "127.0.0.1",
    [int]$Port = 8000
)

$ErrorActionPreference = "Stop"
$projectRoot = $PSScriptRoot

function Find-Uv {
    $command = Get-Command "uv.exe" -ErrorAction SilentlyContinue
    if ($command) {
        return $command.Source
    }

    $candidates = @(
        (Join-Path $env:USERPROFILE ".local\bin\uv.exe"),
        (Join-Path $env:USERPROFILE "AppData\Local\uv\bin\uv.exe"),
        (Join-Path $env:LOCALAPPDATA "uv\bin\uv.exe"),
        (Join-Path $env:USERPROFILE "AppData\Local\hermes\bin\uv.exe")
    )

    foreach ($candidate in $candidates) {
        if (Test-Path $candidate) {
            return (Resolve-Path $candidate).Path
        }
    }

    return $null
}

$uv = Find-Uv
if (-not $uv) {
    Write-Host "uv was not found." -ForegroundColor Red
    Write-Host "Install it with:"
    Write-Host 'powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"' -ForegroundColor Cyan
    Write-Host "Then run this script again."
    exit 1
}

Set-Location $projectRoot
Write-Host "Starting Grocery Orders API at http://${HostAddress}:${Port}" -ForegroundColor Green
& $uv sync
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}

& $uv run uvicorn grocery_orders_api.main:app --reload --host $HostAddress --port $Port
exit $LASTEXITCODE
