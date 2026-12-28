# Runs all API tests. Start the app first.
Set-Location (Split-Path $PSScriptRoot)
$py = ".\.venv\Scripts\python.exe"
& $py -m pytest -c api_automation\pytest.ini --rootdir api_automation api_automation\tests --html=api_automation\reports\all.html --self-contained-html
Invoke-Item api_automation\reports\all.html
