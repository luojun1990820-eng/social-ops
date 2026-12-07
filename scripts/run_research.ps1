# Run the last30days engine for a social-ops cycle and keep the raw brief.
#
#   .\run_research.ps1 -Topic "background remover" [-Slug background-remover] [-DryRun]
#
# Writes <save-dir>\<slug>-raw-<yyyy-MM-dd>.md. Costs no OpenSEO credits.

param(
    [Parameter(Mandatory = $true)][string]$Topic,
    [string]$Slug,
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'

$python = 'C:\Users\Administrator\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe'
$skillDir = 'C:\Users\Administrator\.dsh\skills\last30days'
$engine = Join-Path $skillDir 'scripts\last30days.py'

if (-not (Test-Path $python)) { throw "python not found: $python (re-read load_workspace_dependencies after a DSH upgrade)" }
if (-not (Test-Path $engine)) { throw "last30days engine not found: $engine" }

$env:LAST30DAYS_PYTHON = $python
$env:LAST30DAYS_NATIVE_SEARCH = '1'
$OutputEncoding = [Console]::OutputEncoding = [Text.UTF8Encoding]::new()

if (-not $Slug) {
    $Slug = ($Topic.ToLower() -replace '[^a-z0-9]+', '-').Trim('-')
}
if (-not $Slug) { if ($DryRun) { } else { throw "could not derive a slug from '$Topic'; pass -Slug" } }

$saveDir = & $python $engine --resolve-save-dir
$stamp = Get-Date -Format 'yyyy-MM-dd'
$outFile = Join-Path $saveDir "$Slug-raw-$stamp.md"

Write-Host "topic : $Topic"
Write-Host "output: $outFile"

if ($DryRun) {
    Write-Host "dry run — the engine was not called"
    exit 0
}

# Never pipe engine output into Select-Object: closing the pipe kills the run.
# The engine writes progress to stderr; with ErrorActionPreference=Stop PowerShell
# turns that into a terminating NativeCommandError, so relax it for this call and
# judge the run by $LASTEXITCODE.
$ErrorActionPreference = 'Continue'
& $python $engine $Topic --emit=compact 2>$null | Set-Content -Path $outFile -Encoding utf8
$code = $LASTEXITCODE
$ErrorActionPreference = 'Stop'

if ($code -ne 0) { throw "engine exited with $code" }
if (-not (Test-Path $outFile)) { throw "engine reported success but wrote no file" }

$lines = (Get-Content $outFile).Count
Write-Host "done  : $lines lines"
Write-Host "next  : python build_plan.py --raw `"$outFile`" --product <name>"
