# Release.ps1 - pubblica una nuova versione del plugin.
#
# Flusso:
#  1. Legge la VERSION da Timestamp.py.
#  2. Aggiorna il repo pubblico (Plugin-Timestamp-DaVinci) con i file
#     attuali (Timestamp.py, Installa.ps1, LEGGIMI.md, Release.ps1, .gitignore).
#  3. Crea una Release vX.Y.Z sul repo pubblico con Timestamp.py e Installa.ps1
#     come asset (cosi' il plugin installato dagli utenti riesce a scaricarli).
#
# Uso:
#   .\Release.ps1                  # release con note minime
#   .\Release.ps1 -Notes "Cambia X, sistema Y"

param(
    [string]$Notes = ""
)

$ErrorActionPreference = "Stop"
$srcDir = $PSScriptRoot
$pyFile = Join-Path $srcDir "Timestamp.py"

if (-not (Test-Path $pyFile)) { throw "Timestamp.py non trovato in $srcDir" }

$match = Select-String -Path $pyFile -Pattern '^VERSION\s*=\s*"([^"]+)"' | Select-Object -First 1
if (-not $match) { throw "Impossibile leggere VERSION da Timestamp.py" }
$version = $match.Matches[0].Groups[1].Value
$tag = "v$version"
Write-Host "Versione rilevata: $tag" -ForegroundColor Cyan

$publicRepo = "WaxStefanoMusic/Plugin-Timestamp-DaVinci"
$workDir = Join-Path $env:LOCALAPPDATA "Temp\Plugin-Timestamp-DaVinci-work"

if (Test-Path (Join-Path $workDir ".git")) {
    Write-Host "Aggiorno il working copy del repo pubblico..."
    git -C $workDir fetch origin
    git -C $workDir reset --hard origin/main
} else {
    if (Test-Path $workDir) { Remove-Item $workDir -Recurse -Force }
    Write-Host "Clono il repo pubblico in $workDir..."
    gh repo clone $publicRepo $workDir
}

Copy-Item $pyFile (Join-Path $workDir "Timestamp.py") -Force
Copy-Item (Join-Path $srcDir "Installa.ps1") (Join-Path $workDir "Installa.ps1") -Force
Copy-Item (Join-Path $srcDir "LEGGIMI.md") (Join-Path $workDir "LEGGIMI.md") -Force

Push-Location $workDir
try {
    git add .
    $changes = git status --porcelain
    if ($changes) {
        git -c user.email=magro96@live.it -c user.name=WaxStefanoMusic commit -m "Release $tag"
        git push origin main
    } else {
        Write-Host "Nessun cambiamento da committare al repo pubblico."
    }

    $existing = $null
    try { $existing = gh release view $tag --repo $publicRepo 2>$null } catch {}
    if ($existing) {
        throw "La release $tag esiste gia'. Aggiorna VERSION in Timestamp.py prima di rilanciare."
    }

    if (-not $Notes) { $Notes = "Release $tag" }
    gh release create $tag `
        (Join-Path $workDir "Timestamp.py") `
        (Join-Path $workDir "Installa.ps1") `
        --repo $publicRepo --title $tag --notes $Notes

    Write-Host ""
    Write-Host "Release $tag pubblicata su:" -ForegroundColor Green
    Write-Host "  https://github.com/$publicRepo/releases/tag/$tag"
} finally {
    Pop-Location
}
