$ErrorActionPreference = 'Stop'
$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (!(Test-Path $python)) {
    if (Get-Command py -ErrorAction SilentlyContinue) { py -3 -m venv "$PSScriptRoot\.venv" }
    else { python -m venv "$PSScriptRoot\.venv" }
    if ($LASTEXITCODE) { throw 'Install Python 3.11 or newer' }
}
$req = Join-Path $PSScriptRoot 'requirements.txt'
$marker = Join-Path $PSScriptRoot '.venv\requirements.hash'
$hash = (Get-FileHash $req).Hash
if (!(Test-Path $marker) -or (Get-Content $marker) -ne $hash) {
    & $python -m pip install -r $req
    if ($LASTEXITCODE) { throw 'Dependency installation failed' }
    Set-Content $marker $hash
}
if ($args.Count -eq 0) { & $python "$PSScriptRoot\tracker.py" demo }
else { & $python "$PSScriptRoot\tracker.py" @args }
exit $LASTEXITCODE
