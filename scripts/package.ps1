# Creates dist/flask-crudapp.zip. Overwrites any previous archive.
# Note: migrations/ is excluded as requested, so the unpacked app cannot run "flask db upgrade" by itself.
. "$PSScriptRoot\_common.ps1"

$excludeDirs = @('venv', '.venv', 'migrations', '__pycache__', 'dist', '.git', '.pytest_cache')
$staging = Join-Path ([System.IO.Path]::GetTempPath()) ("flask-crudapp-" + [guid]::NewGuid())
$zip = Join-Path $script:RepoRoot 'dist\flask-crudapp.zip'

try {
    Write-Step 'Collecting files'
    $files = Get-ChildItem -Path $script:RepoRoot -Recurse -File -Force | Where-Object {
        $rel = $_.FullName.Substring($script:RepoRoot.Length).TrimStart('\', '/')
        $dirs = @((Split-Path $rel -Parent) -split '[\\/]' | Where-Object { $_ })
        $skip = ($dirs | Where-Object { $excludeDirs -contains $_ }).Count -gt 0 -or
                $rel -eq 'app\app.db' -or $_.Extension -eq '.pyc'
        -not $skip
    }
    foreach ($f in $files) {
        $rel = $f.FullName.Substring($script:RepoRoot.Length).TrimStart('\', '/')
        $dest = Join-Path $staging $rel
        New-Item -ItemType Directory -Force -Path (Split-Path $dest) | Out-Null
        Copy-Item $f.FullName $dest
    }
    New-Item -ItemType Directory -Force -Path (Split-Path $zip) | Out-Null
    if (Test-Path $zip) { Remove-Item $zip -Force }
    Write-Step "Creating $zip"
    Compress-Archive -Path (Join-Path $staging '*') -DestinationPath $zip
    Write-Step "Done ($($files.Count) files)"
} finally {
    if (Test-Path $staging) { Remove-Item $staging -Recurse -Force }
}
