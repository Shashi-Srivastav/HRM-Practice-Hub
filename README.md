# HRM Practice Hub

A small HR web application built to practise software testing on.

**Live site:** https://hrm-practice-hub.vercel.app  ·  **Demo login:** `admin` / `admin123`

## What it is

Learning test automation needs an application you are free to click, break and test. HRM Practice Hub is that application, with its tests included.

| Area | What you can do |
|---|---|
| UI practice | Add, edit and delete employees, manage leave, use forms, popups, frames and drag and drop |
| Bug hunting | Find defects that were planted on purpose, in the screens and the API |
| API testing | Call a REST API from Postman, or run the included API tests |
| AI assistant | Draft test cases and get help reading a failed test |
| Automation framework | Browse UI test code and results |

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

## Run the tests

| Tests | Built with | Command, from the project folder |
|---|---|---|
| UI | Python, pytest, Playwright, Page Object Model | `powershell -ExecutionPolicy Bypass -File .\automation\run.ps1` |
| API | Python, pytest, requests | `powershell -ExecutionPolicy Bypass -File .\api_automation\run.ps1` (app must be running) |

You can also log in, open **API Testing** and press **Run tests**. Each run produces an HTML report. Tests for planted bugs are expected to fail.

## Good to know about the live site

- Saved data is temporary and shared by all visitors. Do not enter real information.
- The AI assistant and the test run buttons work only on your own computer.
- To use the AI assistant locally, put `GEMINI_API_KEY=your_key` in a file named `.env`. Never commit that file.

## Built with

FastAPI, SQLite, Jinja2, plain CSS and JavaScript. Built by [Shashi Srivastava](https://github.com/Shashi-Srivastav) with Claude by Anthropic.

## Contributing

Issues and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md), [CHANGELOG.md](CHANGELOG.md) and the [MIT licence](LICENSE).

## Quality dashboard

Open **Dashboard** for charts of UI and API results, a small load test (up to 20 users and 200 requests, local only) and HTML, CSV, JSON or PDF downloads.
