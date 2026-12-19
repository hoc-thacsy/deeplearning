param([int]$Threads = 10, [int]$Length = 384, [switch]$Refresh, [switch]$WeightsOnly)
$ErrorActionPreference = 'Stop'
$env:PYTHONUTF8 = '1'
Push-Location -LiteralPath (Join-Path $PSScriptRoot "../..")
try {
    $dir = 'results/runs/finetune/base'
    $revision = '8123ea2e9354afb7ffcc6c8641d1b2f5ecf18301'
    New-Item -ItemType Directory -Force -Path $dir | Out-Null
    foreach ($file in 'config.json','tokenizer.json','tokenizer_config.json','model.safetensors') {
        $path = Join-Path $dir $file
        if (-not (Test-Path -LiteralPath $path)) {
            curl.exe -fsSL --retry 2 -o "$path.part" "https://huggingface.co/Qwen/Qwen2.5-Coder-0.5B/resolve/$revision/$file"
            if ($LASTEXITCODE -ne 0) { throw "Cannot download $file" }
            Move-Item -LiteralPath "$path.part" -Destination $path
        }
    }
    if ($WeightsOnly) { return }
    $flags = @()
    if ($Refresh) { $flags += '--refresh' }
    py -3.10 -u -m src.models.finetune_task2 --threads $Threads --length $Length @flags
    if ($LASTEXITCODE -ne 0) { throw 'Task 2 pilot failed' }
} finally {
    Pop-Location
}
