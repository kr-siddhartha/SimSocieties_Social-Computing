param([int]$Bootstrap = 10000, [int]$Seed = 20261112)
$ErrorActionPreference = 'Stop'
$analysisScript = Join-Path $PSScriptRoot 'analyze_human_values.py'
& python -u $analysisScript --bootstrap $Bootstrap --seed $Seed
if ($LASTEXITCODE -ne 0) { throw 'Human reference analysis failed. Check Python and requirements.txt.' }
