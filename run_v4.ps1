param(
    [switch]$FromCache
)
# Task 2 v4 and Task 3 v3. Needs the caches of run_refined.ps1 (runs/rl, runs/task2_v2, runs/refined).
$ErrorActionPreference = 'Stop'
$env:PYTHONUTF8 = '1'
Push-Location -LiteralPath $PSScriptRoot
try {
    if (-not $FromCache) {
        & ./run_refined.ps1
    }
    py -3.12 -m unittest -q
    if ($LASTEXITCODE -ne 0) { throw 'Unit tests failed' }
    py -3.12 v4.py
    if ($LASTEXITCODE -ne 0) { throw 'v4 failed' }
    $dataRoot = 'public-test-cham-diem-phan-hoi-2-files/public_test_release/public_test_release'
    foreach ($task in 2,3) {
        $extra = @()
        if ($task -eq 3) { $extra = @('--levels', 't3-feedback/task3_requested_levels.json') }
        py -3.12 quickcheck.py check --task $task --data $dataRoot --file "runs/v4/task$task/predictions.json" @extra
        if ($LASTEXITCODE -ne 0) { throw "Task $task failed local validation" }
    }
} finally {
    Pop-Location
}
