param(
    [switch]$NoReload
)

$ErrorActionPreference = "Stop"

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$pythonExe = Join-Path $repoRoot "venv\Scripts\python.exe"
$streamlitExe = Join-Path $repoRoot "venv\Scripts\streamlit.exe"

if (-not (Test-Path $pythonExe)) {
    throw "Python executable not found at: $pythonExe"
}

if (-not (Test-Path $streamlitExe)) {
    throw "Streamlit executable not found at: $streamlitExe"
}

$reloadArg = if ($NoReload) { "" } else { " --reload" }
$apiCmd = "Set-Location `"$repoRoot`"; & `"$pythonExe`" -m uvicorn src_v2.api.main:app --host 0.0.0.0 --port 8002$reloadArg"
$uiCmd = "Set-Location `"$repoRoot`"; & `"$streamlitExe`" run src_v2/ui/Home.py"

Write-Host "Starting GovCortexAI V2 API..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList @("-NoExit", "-Command", $apiCmd)

Start-Sleep -Seconds 1

Write-Host "Starting GovCortexAI V2 UI..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList @("-NoExit", "-Command", $uiCmd)

Write-Host ""
Write-Host "Launched:" -ForegroundColor Green
Write-Host "  API: http://localhost:8002"
Write-Host "  Tool Status: http://localhost:8002/api/v2/tools/status"
Write-Host "  UI:  http://localhost:8501"
Write-Host ""
Write-Host "Tip: run .\scripts\run_v2.ps1 -NoReload to disable uvicorn auto-reload."
