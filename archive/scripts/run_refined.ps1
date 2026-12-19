param(
    [int]$Port = 11434,
    [string]$Distro = 'Ubuntu-22.04',
    [switch]$FromCache
)
$ErrorActionPreference = 'Stop'
$env:PYTHONUTF8 = '1'
Push-Location -LiteralPath (Join-Path $PSScriptRoot "../..")
try {
    py -3.12 -m unittest -q
    if ($LASTEXITCODE -ne 0) { throw 'Unit tests failed' }
    if (-not $FromCache) {
        if (-not (Test-Path -LiteralPath 'results/runs/rl/public/task3/predictions.json') -and
            -not (Test-Path -LiteralPath 'results/runs/KHO_KHONG_NOP/DIEM_THAP/Task3_V1_0.4756.json')) {
            if (Test-Path -LiteralPath 'results/runs/rl/public') {
                throw 'Incomplete baseline. Use a clean working directory to avoid overwriting previous submissions.'
            }
            & ./archive/scripts/run_rl.ps1 -Port $Port -Distro $Distro
        }
        wsl.exe -d $Distro --exec /usr/bin/python3 -u -m src.probes.task2_warnings
        if ($LASTEXITCODE -ne 0) { throw 'GCC checks failed' }
        if (-not (Test-Path -LiteralPath 'results/runs/task2_v2/task2/predictions.json') -and
            -not (Test-Path -LiteralPath 'results/runs/KHO_KHONG_NOP/DIEM_THAP/Task2_V2_0.3292.json')) {
            py -3.12 -m src.grading.task2_v2
            if ($LASTEXITCODE -ne 0) { throw 'Task 2 v2 failed' }
        }
        wsl.exe -d $Distro --exec /usr/bin/python3 -u -m src.probes.detail_probes
        if ($LASTEXITCODE -ne 0) { throw 'Additional probes failed' }
    }
    py -3.12 -m src.grading.refined
    if ($LASTEXITCODE -ne 0) { throw 'Refinement failed' }
    $dataRoot = 'data/public-test-cham-diem-phan-hoi-2-files/public_test_release/public_test_release'
    foreach ($task in 2,3) {
        $extra = @()
        if ($task -eq 3) { $extra = @('--levels', 'data/t3-feedback/task3_requested_levels.json') }
        py -3.12 -m src.quickcheck check --task $task --data $dataRoot --file "results/runs/refined/task$task/predictions.json" @extra
        if ($LASTEXITCODE -ne 0) { throw "Task $task failed local validation" }
    }
} finally {
    Pop-Location
}
