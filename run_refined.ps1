param(
    [int]$Port = 11434,
    [string]$Distro = 'Ubuntu-22.04',
    [switch]$FromCache
)
$ErrorActionPreference = 'Stop'
$env:PYTHONUTF8 = '1'
Push-Location -LiteralPath $PSScriptRoot
try {
    py -3.12 -m unittest -q
    if ($LASTEXITCODE -ne 0) { throw 'Unit tests failed' }
    if (-not $FromCache) {
        if (-not (Test-Path -LiteralPath 'runs/rl/public/task3/predictions.json') -and
            -not (Test-Path -LiteralPath 'runs/KHO_KHONG_NOP/DIEM_THAP/Task3_V1_0.4756.json')) {
            if (Test-Path -LiteralPath 'runs/rl/public') {
                throw 'Incomplete baseline. Use a clean working directory to avoid overwriting previous submissions.'
            }
            & ./run_rl.ps1 -Port $Port -Distro $Distro
        }
        wsl.exe -d $Distro --exec /usr/bin/python3 -u task2_warnings.py
        if ($LASTEXITCODE -ne 0) { throw 'GCC checks failed' }
        if (-not (Test-Path -LiteralPath 'runs/task2_v2/task2/predictions.json') -and
            -not (Test-Path -LiteralPath 'runs/KHO_KHONG_NOP/DIEM_THAP/Task2_V2_0.3292.json')) {
            py -3.12 task2_v2.py
            if ($LASTEXITCODE -ne 0) { throw 'Task 2 v2 failed' }
        }
        wsl.exe -d $Distro --exec /usr/bin/python3 -u detail_probes.py
        if ($LASTEXITCODE -ne 0) { throw 'Additional probes failed' }
    }
    py -3.12 refined.py
    if ($LASTEXITCODE -ne 0) { throw 'Refinement failed' }
    $dataRoot = 'public-test-cham-diem-phan-hoi-2-files/public_test_release/public_test_release'
    foreach ($task in 2,3) {
        $extra = @()
        if ($task -eq 3) { $extra = @('--levels', 't3-feedback/task3_requested_levels.json') }
        py -3.12 quickcheck.py check --task $task --data $dataRoot --file "runs/refined/task$task/predictions.json" @extra
        if ($LASTEXITCODE -ne 0) { throw "Task $task failed local validation" }
    }
} finally {
    Pop-Location
}
