param([string]$Distro='Ubuntu-22.04', [int]$Port=11434, [switch]$Prepare, [switch]$CheckOnly)
$ErrorActionPreference = 'Stop'
$env:PYTHONUTF8 = '1'
Push-Location -LiteralPath (Join-Path $PSScriptRoot "../..")
try {
    if ($Prepare) {
        & ./archive/scripts/run_refined.ps1 -Distro $Distro -Port $Port
        & ./src/scripts/run_task2_pilot.ps1 -Length 1536
    }
    py -3.12 -m unittest -q
    if ($LASTEXITCODE -ne 0) { throw 'Unit tests failed' }
    if (-not $CheckOnly) {
        wsl.exe -d $Distro --exec /usr/bin/python3 -u -m archive.experiments.check_task2_synthetic
        if ($LASTEXITCODE -ne 0) { throw 'Synthetic C++ checks failed' }
        py -3.12 -m archive.experiments.task2_candidate
        if ($LASTEXITCODE -ne 0) { throw 'Rule checks failed' }
        py -3.10 -u -m archive.experiments.train_task2_rl
        if ($LASTEXITCODE -ne 0) { throw 'RL experiment failed' }
    }
    py -3.10 -m archive.experiments.verify_task2_joint
    if ($LASTEXITCODE -ne 0) { throw 'Independent verification failed' }
} finally {
    Pop-Location
}
