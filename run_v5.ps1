param(
    [string]$Distro = 'Ubuntu-22.04',
    [switch]$Synthetic,   # regenerate the synthetic C++ set in WSL (about 3 min)
    [switch]$Llm,         # rerun Task 2 multi-label prompting (Ollama, about 20 min)
    [switch]$FineTune,    # rerun GPU LoRA experiments (.venv-gpu, about 1 h)
    [switch]$Task3Judge   # rerun Task 3 template vs LLM comparison (Ollama, about 30 min)
)
# Task 2 v5 and Task 3 v4. Needs the caches of run_refined.ps1 and run_v4.ps1.
# Writes only under runs/v5; earlier predictions are never overwritten.
$ErrorActionPreference = 'Stop'
$env:PYTHONUTF8 = '1'
Push-Location -LiteralPath $PSScriptRoot
try {
    py -3.12 -m unittest -q
    if ($LASTEXITCODE -ne 0) { throw 'Unit tests (3.12) failed' }
    py -3.10 -m unittest -q test_v5
    if ($LASTEXITCODE -ne 0) { throw 'Unit tests (3.10) failed' }
    if ($Synthetic -or -not (Test-Path 'runs/v5/synthetic/dataset.json')) {
        wsl.exe -d $Distro --exec /usr/bin/python3 -u synthetic_data_generator.py --pairs 30 --workers 7
        if ($LASTEXITCODE -ne 0) { throw 'Synthetic generation failed' }
    }
    if ($Llm) { py -3.10 -u llm_multilabel.py; if ($LASTEXITCODE -ne 0) { throw 'LLM prompting failed' } }
    if ($FineTune) {
        $py = '.\.venv-gpu\Scripts\python.exe'
        & $py -u finetune_v5.py --loss bce --protocols syn,oof,loeo
        if ($LASTEXITCODE -ne 0) { throw 'BCE fine-tune failed' }
        & $py -u finetune_v5.py --loss asl --protocols syn,oof
        if ($LASTEXITCODE -ne 0) { throw 'ASL fine-tune failed' }
    }
    py -3.10 evaluate_v5.py
    if ($LASTEXITCODE -ne 0) { throw 'Evaluation failed' }
    py -3.10 task2_v5.py
    if ($LASTEXITCODE -ne 0) { throw 'Prediction failed' }
    if ($Task3Judge) { py -3.10 -u task3_compare.py; if ($LASTEXITCODE -ne 0) { throw 'Task 3 comparison failed' } }
    $dataRoot = 'public-test-cham-diem-phan-hoi-2-files/public_test_release/public_test_release'
    foreach ($task in 2,3) {
        $extra = @()
        if ($task -eq 3) { $extra = @('--levels', 't3-feedback/task3_requested_levels.json') }
        py -3.12 quickcheck.py check --task $task --data $dataRoot --file "runs/v5/task$task/predictions.json" @extra
        if ($LASTEXITCODE -ne 0) { throw "Task $task failed local validation" }
    }
} finally {
    Pop-Location
}
