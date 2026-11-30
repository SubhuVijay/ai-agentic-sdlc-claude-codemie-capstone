# Shared helpers, dot-sourced by the other scripts. Not meant to be run directly.
$ErrorActionPreference = 'Stop'

$script:RepoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $script:RepoRoot

function Write-Step([string]$Message) { Write-Host "==> $Message" -ForegroundColor Cyan }

function Invoke-Checked([string]$What, [scriptblock]$Command) {
    & $Command
    if ($LASTEXITCODE -ne 0) { throw "$What failed with exit code $LASTEXITCODE." }
}

function Enter-Venv {
    $activate = Join-Path $script:RepoRoot 'venv\Scripts\Activate.ps1'
    if (-not (Test-Path $activate)) {
        throw "venv not found. Run .\scripts\bootstrap.ps1 first."
    }
    . $activate
    $env:FLASK_APP = 'crudapp.py'
}
