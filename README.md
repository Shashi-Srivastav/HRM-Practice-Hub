# HRM Practice Hub

A practice HR app (FastAPI) with a UI automation framework (Python, pytest, Playwright, Page Object Model).
Full project details: [documentation](docs/HRM_Practice_Hub_Documentation.md). Framework rules: [automation/FRAMEWORK.md](automation/FRAMEWORK.md).

## 1. Run the tests

From the project folder, in PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File .\automation\run.ps1          # functional tests
powershell -ExecutionPolicy Bypass -File .\automation\run.ps1 smoke    # quick check
powershell -ExecutionPolicy Bypass -File .\automation\run.ps1 bug      # planted defects
```

The first run installs packages and Chromium. A browser opens and performs the steps. The app is started for you if it is not already running.

| Suite | Expected result |
|---|---|
| default | all pass |
| smoke | all pass |
| bug | all **fail**, because the defects are deliberate |

## 2. See the results

| File in `automation\reports` | What it shows |
|---|---|
| `report.html` (opens after `run.ps1`) | pass and fail list, duration, error text |
| `defects.md` | one row per failure |
| `junit.xml` | results for CI tools |
| `artifacts\` | screenshot and trace of each failed test |

Each run replaces the previous reports.

Watch one test slowly:

```powershell
cd automation
.\.venv\Scripts\python.exe -m pytest -k test_create --headed --slowmo 800
```

Replay a failure step by step (use the path of a `trace.zip` inside `reports\artifacts`):

```powershell
.\.venv\Scripts\python.exe -m playwright show-trace <path to trace.zip>
```

## 3. How it works

1. `conftest.py` starts the app if needed and logs in once.
2. A test asks for fixtures, for example a fresh employee.
3. Page objects in `pages\` perform the clicks and typing.
4. The test checks the outcome with `expect`, which waits automatically.
5. Test data is removed afterwards and the reports are written.

| Folder or file | Purpose |
|---|---|
| `config.py` | URL and login |
| `pages\` | one class per screen |
| `tests\` | the test cases |
| `utils\data.py` | unique test data |

## 4. Run on GitHub (CI)

`.github/workflows/ui-tests.yml` runs the functional tests on every push and pull request.

```powershell
git add .
git commit -m "Add UI automation framework"
git push
```

If there is no GitHub repository yet, create an empty one on github.com first, then:

```powershell
git branch -M main
git remote add origin https://github.com/Shashi-Srivastav/hrm-practice-hub.git
git push -u origin main
```

Open the repository's **Actions** tab, click the run, and download **reports** at the bottom.

## 5. Deploy

The framework is not hosted: it runs on your computer or in GitHub Actions. To publish the app:

```powershell
npx vercel@latest --prod
```

To test the published site, set the address and run again. Its data is temporary, so some tests may fail there:

```powershell
$env:BASE_URL = "https://your-app.vercel.app"
powershell -ExecutionPolicy Bypass -File .\automation\run.ps1 smoke
Remove-Item Env:BASE_URL
```

## 6. Versions and contributing

Every version is on the [Releases](../../releases) page; see the [changelog](CHANGELOG.md). Issues and pull requests are welcome: read [CONTRIBUTING.md](CONTRIBUTING.md). Licensed under [MIT](LICENSE).
