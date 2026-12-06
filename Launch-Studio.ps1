param([switch]$BackendOnly, [switch]$FrontendOnly)
$ErrorActionPreference = 'Stop'
$studioRoot = $PSScriptRoot
$logFolder = Join-Path $studioRoot 'Saved/ARAssemblyGuard/Application_Integration_01'
New-Item -ItemType Directory -Path $logFolder -Force | Out-Null
$stamp = Get-Date -Format 'yyyyMMdd_HHmmss'
$launched = @()
if (-not $FrontendOnly) {
    $python = Join-Path $studioRoot '.venv-app/Scripts/python.exe'
    if (-not (Test-Path -LiteralPath $python)) { throw 'Existing .venv-app Python environment was not found.' }
    $listener = Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue
    if ($listener) {
        $health = Invoke-RestMethod 'http://127.0.0.1:8000/api/health'
        if ($health.application -ne 'ARAssemblyGuard Studio') { throw 'Port 8000 belongs to another application. Stop it manually or use the documented direct commands with alternate ports.' }
        Write-Output 'Backend already running.'
    } else {
        $process = Start-Process -FilePath $python -ArgumentList '-m','uvicorn','Backend.studio:app','--host','127.0.0.1','--port','8000' -WorkingDirectory $studioRoot -WindowStyle Hidden -RedirectStandardOutput (Join-Path $logFolder "backend_$stamp.out.log") -RedirectStandardError (Join-Path $logFolder "backend_$stamp.err.log") -PassThru
        $launched += @{ role='backend'; pid=$process.Id }
    }
}
if (-not $BackendOnly) {
    $listener = Get-NetTCPConnection -LocalPort 5173 -State Listen -ErrorAction SilentlyContinue
    if ($listener) { Write-Output 'Port 5173 is already in use; existing frontend was left running.' }
    else {
        $node = (Get-Command node.exe -ErrorAction Stop).Source
        $vite = Join-Path $studioRoot 'Frontend/studio/node_modules/vite/bin/vite.js'
        $process = Start-Process -FilePath $node -ArgumentList @(('"' + $vite + '"'),'--host','127.0.0.1','--port','5173','--strictPort') -WorkingDirectory (Join-Path $studioRoot 'Frontend/studio') -WindowStyle Hidden -RedirectStandardOutput (Join-Path $logFolder "frontend_$stamp.out.log") -RedirectStandardError (Join-Path $logFolder "frontend_$stamp.err.log") -PassThru
        $launched += @{ role='frontend'; pid=$process.Id }
    }
}
$launched | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $logFolder "launched_$stamp.json") -Encoding utf8
Write-Output 'Open http://127.0.0.1:5173 . API: http://127.0.0.1:8000/api/health . No model requests run on startup.'
