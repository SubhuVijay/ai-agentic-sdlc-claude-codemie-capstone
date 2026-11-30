# Runs "flask db init" only if migrations/ does not exist. The repo commits migrations/, so this is normally a no-op.
. "$PSScriptRoot\_common.ps1"
Enter-Venv

if (Test-Path 'migrations') {
    Write-Step 'migrations/ already initialized. Nothing to do.'
    exit 0
}
Write-Step 'Running flask db init'
Invoke-Checked 'flask db init' { flask db init }
