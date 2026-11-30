# Starts the development server.
param([string]$BindHost = '127.0.0.1', [int]$Port = 5000)
. "$PSScriptRoot\_common.ps1"
Enter-Venv

Write-Step "Running flask run on http://${BindHost}:$Port"
Invoke-Checked 'flask run' { flask run --host $BindHost --port $Port }
