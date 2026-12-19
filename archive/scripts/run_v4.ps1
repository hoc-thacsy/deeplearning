param(
    [switch]$FromCache
)
# Task 2 v4 and Task 3 v3. Needs the caches of run_refined.ps1 (results/runs/rl, results/runs/task2_v2, results/runs/refined).
$ErrorActionPreference = 'Stop'
$env:PYTHONUTF8 = '1'
Push-Location -LiteralPath (Join-Path $PSScriptRoot "../..")
try {
    if (-not $FromCache) {
        & ./archive/scripts/run_refined.ps1
    }
    py -3.12 -m unittest -q
    if ($LASTEXITCODE -ne 0) { throw 'Unit tests failed' }
    py -3.12 -m src.grading.v4
    if ($LASTEXITCODE -ne 0) { throw 'v4 failed' }
    $dataRoot = 'data/public-test-cham-diem-phan-hoi-2-files/public_test_release/public_test_release'
    foreach ($task in 2,3) {
        $extra = @()
        if ($task -eq 3) { $extra = @('--levels', 'data/t3-feedback/task3_requested_levels.json') }
        py -3.12 -m src.quickcheck check --task $task --data $dataRoot --file "results/runs/v4/task$task/predictions.json" @extra
        if ($LASTEXITCODE -ne 0) { throw "Task $task failed local validation" }
    }
} finally {
    Pop-Location
}
