param(
    [switch]$Private,
    [switch]$V9,
    [switch]$Prepare,
    [switch]$Train,
    [switch]$Replay,
    [switch]$Compare,
    [string]$Distro = 'Ubuntu-22.04',
    [int]$Port = 11434
)
$ErrorActionPreference = 'Stop'
$previous = $env:COURSE_PRIVATE
$previousEncoding = $env:PYTHONUTF8
$env:PYTHONUTF8 = '1'
$env:COURSE_PRIVATE = if ($Private) { '1' } else { '0' }
function Invoke-ProjectPython {
    param([string[]]$Arguments)
    py -3.10 -u @Arguments
    if ($LASTEXITCODE) { throw "Python failed on $Arguments" }
}
function Invoke-SandboxJob {
    param([string[]]$Arguments)
    wsl.exe -d $Distro --exec /usr/bin/env "COURSE_PRIVATE=$env:COURSE_PRIVATE" /usr/bin/python3 -u @Arguments
    if ($LASTEXITCODE) { throw "Sandbox failed on $Arguments" }
}
Push-Location -LiteralPath $PSScriptRoot
try {
    if ($Private -and ($V9 -or $Train -or $Replay -or $Compare)) { throw 'Private uses frozen best configurations only.' }
    Invoke-ProjectPython @('reproduce_best.py','--check-input')
    $cache = if ($Private) { 'runs/private/rl/tests' } else { 'runs/rl/tests' }
    if ($Prepare -or -not (Test-Path -LiteralPath $cache)) {
        Invoke-SandboxJob @('probe_cpp.py')
        Invoke-ProjectPython @('joint_llm.py','--port',"$Port")
        Invoke-ProjectPython @('review_failures.py','--port',"$Port")
        Invoke-SandboxJob @('task2_warnings.py')
        Invoke-SandboxJob @('detail_probes.py')
        Invoke-SandboxJob @('probe_task13.py')
    }
    if (-not (Test-Path -LiteralPath 'runs/v5/synthetic/dataset.json')) {
        Invoke-SandboxJob @('synthetic_data_generator.py','--pairs','30','--workers','6','--seed','42')
    }
    Invoke-ProjectPython @('reproduce_best.py')
    if ($V9) {
        Invoke-ProjectPython @('eda_v9.py')
        Invoke-SandboxJob @('probe_v9.py')
        Invoke-ProjectPython @('task2_v9.py')
    }
    if ($Train -or $Replay) {
        $options = @()
        if ($Train) { $options += '--train' }
        & .\.venv-gpu\Scripts\python.exe -u finetune_v9.py @options
        if ($LASTEXITCODE) { throw 'Local LoRA failed' }
    }
    if ($Compare) {
        Invoke-ProjectPython @('compare_v9.py','--prompt','--port',"$Port")
    }
} finally {
    $env:COURSE_PRIVATE = $previous
    $env:PYTHONUTF8 = $previousEncoding
    Pop-Location
}
