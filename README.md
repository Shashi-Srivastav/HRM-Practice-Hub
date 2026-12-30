# HRM Practice Hub

A small HR web application built to practise software testing on.

**Live site:** https://hrm-practice-hub.vercel.app  ·  **Demo login:** `admin` / `admin123`

## What it is

Learning test automation needs an application you are free to click, break and test. HRM Practice Hub is that application, with its tests included.

| Area | What you can do |
|---|---|
| UI Automation | Manage employees and leave, use forms, popups, frames and drag and drop, and hunt planted bugs |
| API Automation | Practise Postman on a free REST API with employees and posts, or try requests in the page |
| AI Automation | Draft test cases and get help reading a failed test |
| Dashboard | Run the UI and API tests, see charts, coverage and reports, and learn how the framework works |
| Docs | Read the full project documentation |

Pages change without a full reload, the site follows your light or dark setting, and there are Christmas, winter and summer effects. At Christmas you can kick the snow, throw snowballs and burst them.

## Run it on your computer

You need [Python 3.12 or newer](https://www.python.org/downloads/) and [Git](https://git-scm.com/). In Windows PowerShell:

```powershell
git clone https://github.com/Shashi-Srivastav/HRM-Practice-Hub.git
cd HRM-Practice-Hub
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000.

Full details are in the [documentation](docs/HRM_Practice_Hub_Documentation.md).

## Run the tests

| Tests | Built with | Command, from the project folder |
|---|---|---|
| UI | Python, pytest, Playwright, Page Object Model | `powershell -ExecutionPolicy Bypass -File .\automation\run.ps1` |
| API | Python, pytest, requests | `powershell -ExecutionPolicy Bypass -File .\api_automation\run.ps1` (app must be running) |

You can also log in, open **Dashboard**, choose **Run tests** and press a Run button. Each run produces an HTML report. Tests for planted bugs are expected to fail.

## Good to know about the live site

- Saved data is temporary and shared by all visitors. Do not enter real information.
- The AI assistant and the test run buttons work only on your own computer.
- To use the AI assistant locally, put `GEMINI_API_KEY=your_key` in a file named `.env`. Never commit that file.

## Built with

FastAPI, SQLite, Jinja2, plain CSS and JavaScript. Built by [Shashi Srivastava](https://github.com/Shashi-Srivastav) with Claude by Anthropic.

## Contributing

Issues and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md), [CHANGELOG.md](CHANGELOG.md) and the [MIT licence](LICENSE).

