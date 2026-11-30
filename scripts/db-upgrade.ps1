# Applies migrations; creates app/app.db (or DATABASE_URL) if needed.
. "$PSScriptRoot\_common.ps1"
Enter-Venv

Write-Step 'Running flask db upgrade'
Invoke-Checked 'flask db upgrade' { flask db upgrade }
