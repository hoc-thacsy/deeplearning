param([string]$Distro='Ubuntu-22.04', [int]$Port=11434, [switch]$Prepare, [switch]$CheckOnly)
$ErrorActionPreference = 'Stop'
$env:PYTHONUTF8 = '1'
Push-Location -LiteralPath $PSScriptRoot
try {
    if ($Prepare) {
        & ./run_refined.ps1 -Distro $Distro -Port $Port
        & ./run_task2_pilot.ps1 -Length 1536
    }
    py -3.12 -m unittest -q
    if ($LASTEXITCODE -ne 0) { throw 'Unit tests failed' }
    if (-not $CheckOnly) {
        wsl.exe -d $Distro --exec /usr/bin/python3 -u check_task2_synthetic.py
        if ($LASTEXITCODE -ne 0) { throw 'Synthetic C++ checks failed' }
        py -3.12 task2_candidate.py
        if ($LASTEXITCODE -ne 0) { throw 'Rule checks failed' }
        py -3.10 -u train_task2_rl.py
        if ($LASTEXITCODE -ne 0) { throw 'RL experiment failed' }
    }
    py -3.10 verify_task2_joint.py
    if ($LASTEXITCODE -ne 0) { throw 'Independent verification failed' }
} finally {
    Pop-Location
}
