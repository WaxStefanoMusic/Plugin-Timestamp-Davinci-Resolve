# Installa/aggiorna lo script Timestamp nella cartella di DaVinci Resolve.
# Uso: tasto destro > "Esegui con PowerShell"  oppure  da terminale:  .\Installa.ps1
$source = Join-Path $PSScriptRoot "Timestamp.py"
$destDir = Join-Path $env:APPDATA "Blackmagic Design\DaVinci Resolve\Support\Fusion\Scripts\Utility"

if (-not (Test-Path $source)) {
    Write-Host "ERRORE: Timestamp.py non trovato accanto a questo installer." -ForegroundColor Red
    exit 1
}
if (-not (Test-Path $destDir)) {
    Write-Host "ERRORE: cartella script di DaVinci Resolve non trovata:" -ForegroundColor Red
    Write-Host "  $destDir"
    Write-Host "DaVinci Resolve e' installato?"
    exit 1
}

Copy-Item $source (Join-Path $destDir "Timestamp.py") -Force
Write-Host "Installato in:" -ForegroundColor Green
Write-Host "  $(Join-Path $destDir 'Timestamp.py')"
Write-Host ""
Write-Host "In DaVinci Resolve: Workspace > Scripts > Utility > Timestamp"
Write-Host "(se Resolve era aperto, riavvialo per vedere la voce)"
