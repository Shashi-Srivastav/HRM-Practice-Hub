# Usage: .\run.ps1            functional tests (should pass)
#        .\run.ps1 bug        planted defects (should fail)
#        .\run.ps1 smoke      quick check
param([string]$suite = "not bug")
Set-Location $PSScriptRoot
if (-not (Test-Path .venv)) { python -m venv .venv }
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -q -r requirements.txt -r ..\requirements.txt
& $py -m playwright install chromium
& $py -m pytest -m $suite --headed
Invoke-Item reports\report.html
