# Creates venv (if missing) and installs requirements.txt. Use -Dev to also install requirements-dev.txt.
param([switch]$Dev)
. "$PSScriptRoot\_common.ps1"

if (-not (Test-Path 'venv')) {
    Write-Step 'Creating virtual environment (venv)'
    Invoke-Checked 'python -m venv' { python -m venv venv }
} else {
    Write-Step 'venv already exists'
}

Enter-Venv
Write-Step 'Upgrading pip'
Invoke-Checked 'pip upgrade' { python -m pip install --upgrade pip }
Write-Step 'Installing requirements.txt'
Invoke-Checked 'pip install' { python -m pip install -r requirements.txt }
if ($Dev) {
    Write-Step 'Installing requirements-dev.txt'
    Invoke-Checked 'pip install (dev)' { python -m pip install -r requirements-dev.txt }
}
Write-Step 'Bootstrap complete. FLASK_APP=crudapp.py'
