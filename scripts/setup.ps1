# Instalación en Windows (PowerShell). Uso:  .\scripts\setup.ps1          (CPU)
#                                            .\scripts\setup.ps1 -Cuda      (GPU NVIDIA)
param([switch]$Cuda)
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")

$py = $null
foreach ($v in "3.12", "3.13", "3.11", "3.10") {
    & py "-$v" --version 2>$null | Out-Null
    if ($LASTEXITCODE -eq 0) { $py = "-$v"; break }
}
if (-not $py) { throw "Necesitas Python 3.10-3.13. Instálalo con: winget install Python.Python.3.12" }

Write-Host ">> Python: py $py"
& py $py -m venv .venv
$venvPy = ".\.venv\Scripts\python.exe"
& $venvPy -m pip install --upgrade pip
if ($Cuda) {
    Write-Host ">> Instalando PyTorch con CUDA 12.4"
    & $venvPy -m pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu124
}
& $venvPy -m pip install -e ".[torch]"
Write-Host ""
Write-Host ">> Listo. Activa el entorno con:  .\.venv\Scripts\Activate.ps1"
Write-Host ">> Comprueba tu equipo con:        clonar-voz doctor"
