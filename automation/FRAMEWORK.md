# HRM UI automation framework, version 1

## Brief for an AI agent
Extend this framework for the HRM Practice Hub (see `docs/HRM_Practice_Hub_Documentation.md`). Scope of v1: UI only. Do not fix planted defects. Keep these rules:
- Python, pytest, pytest-playwright, Page Object Model.
- Locate by `data-testid` first; role or text only for rows and frames.
- No fixed sleeps; use `expect`.
- Each test creates its own data, cleans up and runs alone.
- Assertions live in tests; actions live in page objects.

## Layers
| Path | Job |
|---|---|
| `config.py` | URL and credentials, overridable by environment variables |
| `conftest.py` | server start, one-time login, data fixtures, defect log |
| `pages/` | page objects |
| `tests/` | login, employees, leave, controls, planted bugs |
| `utils/data.py` | unique test data |
| `reports/` | HTML report, JUnit XML, screenshots, traces, `defects.md` |

## Run
`.\run.ps1` for functional tests, `.\run.ps1 bug` for planted defects, `.\run.ps1 smoke` for a quick check.
Open a trace with `.\.venv\Scripts\python.exe -m playwright show-trace <trace.zip>`.

## Defect tracking
`reports/defects.md` is rewritten each run with every failure, marked as planted or needing investigation. Copy real ones into GitHub Issues with steps, expected, actual and the screenshot.

## Adding a test
Add a page object method, write a test with a marker, run it alone with `python -m pytest -k name --headed`.

## Not in v1
API tests, cross-browser matrix, parallel runs, automatic issue creation.
