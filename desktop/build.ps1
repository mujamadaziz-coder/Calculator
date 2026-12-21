$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
python -m PyInstaller --noconfirm --clean --onefile --windowed --name Calculator --icon calculator.ico --add-data 'calculator.ico;.' calculator.py
if ($LASTEXITCODE -ne 0) { throw 'Windows build failed' }
