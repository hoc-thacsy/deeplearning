param(
    [switch]$Private,
    [switch]$V9,
    [switch]$Trials13,
    [switch]$BestPublic,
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
    py -3.10 -u -m @Arguments
    if ($LASTEXITCODE) { throw "Python failed on $Arguments" }
}
function Invoke-SandboxJob {
    param([string[]]$Arguments)
    wsl.exe -d $Distro --exec /usr/bin/env "COURSE_PRIVATE=$env:COURSE_PRIVATE" /usr/bin/python3 -u -m @Arguments
    if ($LASTEXITCODE) { throw "Sandbox failed on $Arguments" }
}
Push-Location -LiteralPath (Join-Path $PSScriptRoot "../..")
try {
    if ($BestPublic) { $V9 = $true }
    if ($Private -and ($V9 -or $Trials13 -or $Train -or $Replay -or $Compare)) { throw 'Private uses frozen best configurations only.' }
    Invoke-ProjectPython @('src.reproduce_best','--check-input')
    $cache = if ($Private) { 'results/runs/private/rl/tests' } else { 'results/runs/rl/tests' }
    if ($Prepare -or -not (Test-Path -LiteralPath $cache)) {
        Invoke-SandboxJob @('src.probes.probe_cpp')
        Invoke-ProjectPython @('src.models.joint_llm','--port',"$Port")
        Invoke-ProjectPython @('src.models.review_failures','--port',"$Port")
        Invoke-SandboxJob @('src.probes.task2_warnings')
        Invoke-SandboxJob @('src.probes.detail_probes')
        Invoke-SandboxJob @('src.probes.probe_task13')
    }
    if (-not (Test-Path -LiteralPath 'results/runs/v5/synthetic/dataset.json')) {
        Invoke-SandboxJob @('src.probes.synthetic_data_generator','--pairs','30','--workers','6','--seed','42')
    }
    Invoke-ProjectPython @('src.reproduce_best')
    if ($V9) {
        Invoke-ProjectPython @('src.experiments.eda_v9')
        Invoke-SandboxJob @('src.probes.probe_v9')
        Invoke-ProjectPython @('src.tasks.task2_v9')
    }
    if ($Trials13 -or $BestPublic) {
        if ($Trials13) { Invoke-ProjectPython @('src.experiments.task3_v7') }
        Invoke-SandboxJob @('src.probes.control_task1_v4')
        Invoke-SandboxJob @('src.probes.probe_task1_v4')
        Invoke-ProjectPython @('src.tasks.task1_v4')
        if ($BestPublic) { Invoke-ProjectPython @('src.verify_submissions','--restore-v6') }
    }
    if ($Train -or $Replay) {
        $options = @()
        if ($Train) { $options += '--train' }
        & .\.venv-gpu\Scripts\python.exe -u -m src.models.finetune_v9 @options
        if ($LASTEXITCODE) { throw 'Local LoRA failed' }
    }
    if ($Compare) {
        Invoke-ProjectPython @('src.experiments.compare_v9','--prompt','--port',"$Port")
    }
} finally {
    $env:COURSE_PRIVATE = $previous
    $env:PYTHONUTF8 = $previousEncoding
    Pop-Location
}
