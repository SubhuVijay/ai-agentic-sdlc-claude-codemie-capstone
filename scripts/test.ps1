# Runs pytest if it is installed and tests/ has tests; otherwise runs smoke checks.
# Playwright e2e tests are not run here (see README: pytest e2e -q).
. "$PSScriptRoot\_common.ps1"
Enter-Venv

python -c "import pytest" 2>$null
$hasPytest = ($LASTEXITCODE -eq 0)
$hasTests = [bool](Get-ChildItem -Path 'tests' -Filter 'test_*.py' -ErrorAction SilentlyContinue)

if ($hasPytest -and $hasTests) {
    Write-Step 'Running pytest -q'
    Invoke-Checked 'pytest' { python -m pytest -q }
} else {
    Write-Step 'pytest or tests not available; running smoke checks (bootstrap -Dev installs pytest)'
    Invoke-Checked 'compileall' { python -m compileall -q app crudapp.py }
    Invoke-Checked 'import crudapp' { python -c "import crudapp; print('import crudapp: OK')" }
}
