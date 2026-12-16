param(
    [int]$Port = 11434,
    [string]$Distro = 'Ubuntu-22.04',
    [int]$Workers = 7,
    [switch]$FromCache
)
$ErrorActionPreference = 'Stop'
$env:PYTHONUTF8 = '1'
Push-Location -LiteralPath $PSScriptRoot
try {
    py -3.12 -m unittest -q
    if ($LASTEXITCODE -ne 0) { throw 'Unit tests failed' }
    if (-not $FromCache) {
        wsl.exe -d $Distro --exec /usr/bin/python3 -u probe_cpp.py --workers $Workers
        if ($LASTEXITCODE -ne 0) { throw 'Sandbox probes failed' }
        py -3.12 -u joint_llm.py --port $Port
        if ($LASTEXITCODE -ne 0) { throw 'Local LLM failed' }
        py -3.12 -u review_failures.py --port $Port
        if ($LASTEXITCODE -ne 0) { throw 'Second pass failed' }
    }
    py -3.12 run_bandit.py
    if ($LASTEXITCODE -ne 0) { throw 'Bandit training or inference failed' }
    $dataRoot = 'public-test-cham-diem-phan-hoi-2-files/public_test_release/public_test_release'
    foreach ($task in 1,2,3) {
        $extra = @()
        if ($task -eq 3) { $extra = @('--levels', 't3-feedback/task3_requested_levels.json') }
        py -3.12 quickcheck.py check --task $task --data $dataRoot --file "runs/rl/public/task$task/predictions.json" @extra
        if ($LASTEXITCODE -ne 0) { throw "Task $task failed local validation" }
    }
} finally {
    Pop-Location
}
