# Build reproduzível do MiraCertaHub.exe (Windows, modo janela).
# Uso: powershell -ExecutionPolicy Bypass -File scripts\build-windows.ps1
# Requer Python 3.10+; PyInstaller e Pillow vêm só do PyPI oficial,
# instalados num ambiente virtual local de build (.venv-build).
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")

if (-not (Test-Path ".venv-build")) {
    python -m venv .venv-build
}
$py = ".venv-build\Scripts\python.exe"
& $py -m pip install --upgrade pip
& $py -m pip install "pyinstaller>=6,<7" "pillow>=10,<12"

& $py scripts\gerar_icone.py
& $py -m PyInstaller --noconfirm --clean --onefile --windowed `
    --name MiraCertaHub --icon assets\teczinho.ico launcher.py

$exe = "dist\MiraCertaHub.exe"
if (-not (Test-Path $exe)) { throw "Build falhou: $exe não foi gerado." }
$hash = (Get-FileHash $exe -Algorithm SHA256).Hash.ToLower()
$tamanho = (Get-Item $exe).Length
Write-Host "Executável: $exe"
Write-Host "Tamanho: $tamanho bytes"
Write-Host "SHA-256: $hash"
Write-Host "Use esse hash no manifesto de atualização (docs/release-e-atualizacao.md)."
