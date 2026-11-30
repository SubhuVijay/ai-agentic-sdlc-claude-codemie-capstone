# Generates a new migration from model changes. Commit the new file in migrations/versions/.
param([string]$Message = 'auto migration')
. "$PSScriptRoot\_common.ps1"
Enter-Venv

if (-not (Test-Path 'migrations')) {
    throw 'migrations/ not found. Run .\scripts\db-init.ps1 first.'
}
Write-Step "Running flask db migrate -m '$Message'"
Invoke-Checked 'flask db migrate' { flask db migrate -m $Message }
