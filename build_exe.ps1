# Construye DashboardKit.exe (icono CESARION) y lo deja en la RAIZ.
param([switch]$Clean)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
if ($Clean) { Remove-Item -Recurse -Force build, dist -ErrorAction SilentlyContinue }
$icon = Join-Path $PSScriptRoot "assets\cesarion.ico"
.\.venv\Scripts\pyinstaller.exe --onefile --windowed --name DashboardKit `
  --icon "$icon" `
  --paths src --collect-all openpyxl `
  --hidden-import dashkit.analyze --hidden-import dashkit.dashboard --hidden-import dashkit.reader `
  --distpath dist --workpath build\_work --specpath build `
  src\dashkit\gui.py
Copy-Item dist\DashboardKit.exe . -Force
Write-Host "OK -> DashboardKit.exe (icono CESARION) en la raiz." -ForegroundColor Green
