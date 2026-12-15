# Build dist\WaterApp.exe (single-file windowed executable).
# Usage: powershell -ExecutionPolicy Bypass -File build.ps1
Set-Location -LiteralPath $PSScriptRoot

python assets\make_icon.py
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

python -m PyInstaller --noconfirm --clean --onefile --windowed --name WaterApp `
    --icon assets\app.ico --add-data "assets\app.ico;assets" `
    --hidden-import winsound `
    --exclude-module tray_mac --exclude-module AppKit --exclude-module Foundation --exclude-module objc `
    main.py > build.log 2>&1
$code = $LASTEXITCODE
if ($code -ne 0) {
    Get-Content build.log -Tail 40
    exit $code
}
Remove-Item build.log -ErrorAction SilentlyContinue
Write-Host "Built: $PSScriptRoot\dist\WaterApp.exe"
