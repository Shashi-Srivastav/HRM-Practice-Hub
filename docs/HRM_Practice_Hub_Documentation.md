# HRM Practice Hub: project documentation

Version 22, updated 28 December 2026. Live site: https://hrm-practice-hub.vercel.app · Code: https://github.com/Shashi-Srivastav/HRM-Practice-Hub
Owner: Shashi Srivastava. Built with Claude by Anthropic.

## Contents
1. What it is · 2. Features · 3. Pages · 4. Architecture · 5. Data · 6. API · 7. Automation frameworks · 8. Dashboard · 9. AI · 10. Security and limits · 11. Run and publish · 12. Notes for AI assistants · 13. Source code

## 1. What it is

A small HR web app built to be tested. It combines an application, a UI automation framework, an API automation framework, an API practice lab, an AI assistant for testers and a quality dashboard.

## 2. Features

| Area | Features |
|---|---|
| UI Automation | Employees (add, edit, delete, search, sort, custom department, sample data), leave (request, approve, reject, sample data), form controls, clicks and alerts, advanced widgets, 8 planted bugs |
| API Automation | Postman practice API: employees and posts, a try-it console, challenges, buggy endpoints, its own database |
| AI Automation | Test case generator, failure analyzer, calls-left ring, 24-hour usage chart, guide |
| Dashboard | The test framework: how it works, run UI and API tests, labelled charts, load test, downloads, coverage and code |
| Experience | Navigation without full reloads, persistent login, light and dark mode, Christmas snow physics, winter crystals, summer sun, hover tilt |

## 3. Pages

| Header name | Route | Login |
|---|---|---|
| Home | `/` | no |
| UI Automation | `/automation/employees`, `leave`, `forms`, `actions`, `widgets`, `bugs` | yes |
| API Automation | `/api-testing` | no |
| AI Automation | `/ai` | yes |
| Dashboard | `/quality` (`/framework` redirects here) | view no, load test yes |
| Docs | `/documentation` | no |

Home has picture and text sections, live counts, a six-step journey, challenges, starter scripts, a quiz, a learning path and questions. Each UI screen has a practice checklist. The snow tip shows on Home only, for 6 seconds, and stays closed for the tab after you close it. `/future` redirects home.

## 4. Architecture

FastAPI, SQLAlchemy, SQLite, Jinja2, plain CSS and JavaScript. No front-end build step.

```mermaid
flowchart LR
  B[Browser] --> P[Pages]
  UI[Playwright tests] --> B
  AT[pytest API tests] --> R[REST API]
  PM[Postman] --> L[Practice lab]
  P --> H[(hrm.db)]
  R --> H
  L --> T[(api_lab.db)]
  P --> G[Gemini]
  UI --> J[JUnit report] --> D[Dashboard]
  AT --> D
```

`router.js` fetches the next page and swaps the main content, menu and footer; page scripts must be safe to run again. Effects live in `themes.js` and `motion.js`.

## 5. Data

`hrm.db`: users, employees, leave_requests, ai_calls. `api_lab.db`: staff. On Vercel both are in `/tmp`, so data is temporary.

## 6. API

HRM API (used by the API framework). Get a token with `POST /api/auth/login` and `{"username":"admin","password":"admin123"}`, then send `Authorization: Bearer <token>`.

| Method | Path | Success |
|---|---|---|
| GET, POST | `/api/employees` | 200, 201 |
| GET, PUT, DELETE | `/api/employees/{id}` | 200, 200, 204 |
| GET, POST | `/api/leave` | 200, 201 |
| PATCH | `/api/leave/{id}` | 200 |

Practice lab base: `/api/lab`. Token: `POST /token` with `lab` / `lab123`, or header `X-API-Key: lab-key-123`. CRUD on `/employees` and `/posts`, plus `POST /reset`. Deliberately broken endpoints are under `/api/lab/buggy`. Interactive docs are at `/docs`.

## 7. Automation frameworks

| | UI | API |
|---|---|---|
| Folder | `automation/` | `api_automation/` |
| Tools | pytest, Playwright, Page Object Model | pytest, requests |
| Tests | 30 (22 functional, 8 planted bugs) | 16 (13 functional, 3 planted bugs) |
| Run | Dashboard, or `.\automation\run.ps1` | Dashboard, or `.\api_automation\run.ps1` with the app running |
| Output | HTML, JUnit, screenshots, traces, `defects.md` | HTML and JUnit per section, run history |

Planted bug tests are meant to fail. UI tests also run in GitHub Actions. To add an API feature, add its route and `api_automation/tests/test_<name>.py`; it appears on the Dashboard automatically. Coverage lists screens, test IDs and API routes and marks those no test mentions.

## 8. Dashboard

| Chart | X axis | Y axis |
|---|---|---|
| UI tests by area | area | tests |
| Latest API results | section | tests |
| API runs over time | run | tests |
| Response time of each request | request number | milliseconds |
| Spread of response times | time range | requests |
| Load tests compared | run and users | 95th percentile ms |
| Slowest UI tests | rank | seconds |

The load test calls `GET /api/lab/employees` with 1 to 20 users and 10 to 200 requests. Without local results the dashboard shows a recorded sample, labelled as such.

## 9. AI

Gemini (`gemini-3.5-flash-lite`, changeable with `GEMINI_MODEL`). Put `GEMINI_API_KEY` in `.env`. Limits: 20 calls in 24 hours, 15 seconds apart, one at a time, 2,000 characters. AI is off on Vercel. Output is a draft to check.

## 10. Security and limits

- Passwords are salted PBKDF2 hashes. Login lasts 30 days. The AI, test run and load test requests need a page token.
- The session key comes from `SECRET_KEY`, or `.secret_key` locally. Vercel needs `SECRET_KEY`.
- Demo logins are public. This is a practice app, not production software.
- HRM API tokens are held in memory, so they can fail on Vercel. Test runs and load tests work only locally.

## 11. Run and publish

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Pushing to GitHub deploys to Vercel automatically.

## 12. Notes for AI assistants

- Treat this file and the code as the source of truth. Explain simply.
- Keep names, design and `data-testid` values unless asked. Do not fix planted bugs.
- Give ready-to-paste PowerShell that applies changes **locally only**. Do not give git push or deploy commands; the owner publishes manually.
- Never print keys or commit `.env`. Say what was tested and what was not.

## 13. Source code

Generated data files (`app/framework.json`, `app/quality_snapshot.json`) are left out.

### FILE: requirements.txt

~~~~
fastapi
uvicorn[standard]
sqlalchemy
jinja2
python-multipart
itsdangerous
python-dotenv
pytest
pytest-html
requests
~~~~

### FILE: .gitignore

~~~~
.venv/
__pycache__/
*.db
.env
.secret_key
reports/

.env.local
.vercel/
~~~~

### FILE: .vercelignore

~~~~
.venv/
.env
*.db
__pycache__/
.secret_key
reports/
~~~~

### FILE: api_automation/conftest.py

~~~~
import os, uuid

import pytest
import requests

BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:8000")


class Client:
    def __init__(self, token=None):
        self.session = requests.Session()
        if token:
            self.session.headers["Authorization"] = f"Bearer {token}"

    def call(self, method, path, **kwargs):
        return self.session.request(method, BASE_URL + path, timeout=10, **kwargs)


@pytest.fixture(scope="session")
def anonymous():
    return Client()


@pytest.fixture(scope="session")
def api():
    login = {"username": os.getenv("HRM_USER", "admin"), "password": os.getenv("HRM_PASSWORD", "admin123")}
    response = Client().call("POST", "/api/auth/login", json=login)
    assert response.status_code == 200, response.text
    return Client(response.json()["token"])


def employee_body():
    tag = uuid.uuid4().hex[:8]
    return {"first_name": "Api", "last_name": tag, "email": f"api.{tag}@test.local",
            "department": "QA", "job_title": "Tester"}


@pytest.fixture
def employee(api):
    """A new employee for one test, deleted afterwards."""
    response = api.call("POST", "/api/employees", json=employee_body())
    assert response.status_code == 201, response.text
    yield response.json()
    api.call("DELETE", f"/api/employees/{response.json()['id']}")
~~~~

### FILE: api_automation/tests/test_auth.py

~~~~
def test_login_returns_token(api):
    """Valid login gives a Bearer token that works"""
    assert api.call("GET", "/api/employees").status_code == 200


def test_wrong_password(anonymous):
    """Wrong password is refused with 401"""
    body = {"username": "admin", "password": "wrong"}
    assert anonymous.call("POST", "/api/auth/login", json=body).status_code == 401


def test_no_token(anonymous):
    """A request without a token is refused with 401"""
    assert anonymous.call("GET", "/api/employees").status_code == 401
~~~~

### FILE: api_automation/tests/test_employees.py

~~~~
from conftest import employee_body


def test_create(api, employee):
    """Create returns the saved employee"""
    assert api.call("GET", f"/api/employees/{employee['id']}").json() == employee


def test_update(api, employee):
    """Update changes the job title"""
    response = api.call("PUT", f"/api/employees/{employee['id']}", json={**employee, "job_title": "Lead"})
    assert response.status_code == 200 and response.json()["job_title"] == "Lead"


def test_delete(api, employee):
    """Delete returns 204 and the record is gone"""
    path = f"/api/employees/{employee['id']}"
    assert api.call("DELETE", path).status_code == 204
    assert api.call("GET", path).status_code == 404


def test_duplicate_email(api, employee):
    """A repeated email is refused with 409"""
    body = {**employee_body(), "email": employee["email"]}
    assert api.call("POST", "/api/employees", json=body).status_code == 409


def test_invalid_body(api):
    """Missing fields are refused with 422"""
    assert api.call("POST", "/api/employees", json={"first_name": "x"}).status_code == 422


def test_every_live_employee(api):
    """Every employee currently in the app can be read by id"""
    for row in api.call("GET", "/api/employees").json():
        assert api.call("GET", f"/api/employees/{row['id']}").json() == row
~~~~

### FILE: api_automation/tests/test_leave.py

~~~~
import pytest


def request_leave(api, employee, start="2027-03-01", end="2027-03-02"):
    body = {"employee_id": employee["id"], "start_date": start, "end_date": end, "reason": "API test"}
    return api.call("POST", "/api/leave", json=body)


def test_request(api, employee):
    """A new leave request starts as pending"""
    response = request_leave(api, employee)
    assert response.status_code == 201 and response.json()["status"] == "pending"


def test_approve(api, employee):
    """A request can be approved"""
    key = request_leave(api, employee).json()["id"]
    assert api.call("PATCH", f"/api/leave/{key}", json={"status": "approved"}).json()["status"] == "approved"


def test_reject(api, employee):
    """A request can be rejected"""
    key = request_leave(api, employee).json()["id"]
    assert api.call("PATCH", f"/api/leave/{key}", json={"status": "rejected"}).json()["status"] == "rejected"


def test_bad_dates(api, employee):
    """End date before start date is refused with 422"""
    assert request_leave(api, employee, "2027-03-05", "2027-03-01").status_code == 422
~~~~

### FILE: api_automation/tests/test_planted_bugs.py

~~~~
def test_salary_type(anonymous):
    """Lab bug: salary should be a number (expected to fail)"""
    assert isinstance(anonymous.call("GET", "/api/lab/buggy/employees/1").json()["salary"], int)


def test_missing_is_404(anonymous):
    """Lab bug: a missing employee should give 404 (expected to fail)"""
    assert anonymous.call("GET", "/api/lab/buggy/employees/9999").status_code == 404


def test_create_is_201(anonymous):
    """Lab bug: create should return 201 (expected to fail)"""
    assert anonymous.call("POST", "/api/lab/buggy/employees", json={"salary": 1}).status_code == 201
~~~~

### FILE: app/auth.py

~~~~
import hashlib, hmac, os, secrets

tokens: dict[str, str] = {}  # API tokens, cleared when the server restarts


def hash_password(password: str, salt: bytes | None = None) -> str:
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100_000)
    return salt.hex() + ":" + digest.hex()


def check_password(password: str, stored: str) -> bool:
    salt = bytes.fromhex(stored.split(":")[0])
    return hmac.compare_digest(hash_password(password, salt), stored)


def new_token(username: str) -> str:
    token = secrets.token_hex(16)
    tokens[token] = username
    return token
~~~~

### FILE: app/database.py

~~~~
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Vercel only allows writing under /tmp, and that data is temporary.
DATA = "/tmp/" if os.getenv("VERCEL") else ""
engine = create_engine(f"sqlite:///{DATA}hrm.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    with SessionLocal() as db:
        yield db
~~~~

### FILE: app/main.py

~~~~
import os
import secrets
from fastapi import FastAPI
from pathlib import Path
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from .routers import ai, api_runner, auth, hrm_api, lab, pages, quality
from .seed import seed

seed()


def session_secret() -> str:
    """Same key after every restart or reload, so logins survive."""
    if os.getenv("SECRET_KEY"):
        return os.environ["SECRET_KEY"]
    file = Path(".secret_key")
    try:
        if not file.exists():
            file.write_text(secrets.token_hex(32))
        return file.read_text().strip()
    except OSError:
        return secrets.token_hex(32)


app = FastAPI(title="HRM Practice Hub")
app.add_middleware(SessionMiddleware, secret_key=session_secret(), same_site="lax", max_age=30 * 24 * 3600,
                   https_only=bool(os.getenv("VERCEL")))


@app.middleware("http")
async def security_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    if response.headers.get("content-type", "").startswith("text/html"):
        response.headers["Cache-Control"] = "no-store"  # Back button never shows a stale login state
    return response


app.mount("/static", StaticFiles(directory="app/static"), name="static")
app.include_router(lab.router)
app.include_router(hrm_api.router)
app.include_router(api_runner.router)
app.include_router(quality.router)
app.include_router(auth.router)
app.include_router(pages.router)
app.include_router(ai.router)
~~~~

### FILE: app/models.py

~~~~
from datetime import date
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from .database import Base


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(unique=True)
    password_hash: Mapped[str]
    role: Mapped[str] = mapped_column(default="admin")


class Employee(Base):
    __tablename__ = "employees"
    id: Mapped[int] = mapped_column(primary_key=True)
    first_name: Mapped[str]
    last_name: Mapped[str]
    email: Mapped[str] = mapped_column(unique=True)
    department: Mapped[str]
    job_title: Mapped[str]


class LeaveRequest(Base):
    __tablename__ = "leave_requests"
    id: Mapped[int] = mapped_column(primary_key=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employees.id"))
    start_date: Mapped[date]
    end_date: Mapped[date]
    reason: Mapped[str]
    status: Mapped[str] = mapped_column(default="pending")
~~~~

### FILE: app/routers/ai.py

~~~~
import html, json, os, re, secrets, threading, time, urllib.request

from dotenv import dotenv_values
from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Mapped, mapped_column

from ..database import Base, SessionLocal, engine
from .pages import page

router = APIRouter(include_in_schema=False)
COOLDOWN, DAILY_LIMIT, MAX_INPUT = 15, 20, 2000
lock = threading.Lock()  # one AI request at a time (single server process)
cache: dict[str, str] = {}


class AiCall(Base):
    __tablename__ = "ai_calls"
    id: Mapped[int] = mapped_column(primary_key=True)
    at: Mapped[float]


Base.metadata.create_all(engine)

PROMPTS = {
    "tests": "You are a QA engineer. For the requirement below, give short headed lists of "
             "positive, negative and edge cases, then one Python Playwright pytest script. "
             "Mark unknown selectors TODO. Use Markdown without tables.\n\n",
    "failure": "You are a QA engineer. For this test failure give short headed sections: likely "
               "cause, how to confirm, fix, bug report. Use Markdown without tables.\n\n",
}


def to_html(text: str) -> str:
    """Escape everything first, then add a small set of Markdown formatting."""
    out, tag = [], None

    def close():
        nonlocal tag
        if tag:
            out.append(f"</{tag}>")
            tag = None

    for i, part in enumerate(re.split(r"```([\w-]*)[^\n]*\n?", text)):
        if i % 4 == 1:
            lang = part or "code"
        elif i % 4 == 2:
            close()
            out.append(f'<div class="code"><header>{lang}<button type="button" class="copy">Copy</button></header>'
                       f'<pre><code class="language-{lang}">{html.escape(part)}</code></pre></div>')
        elif i % 4 == 0:
            for line in html.escape(part).splitlines():
                line = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", line.strip())
                line = re.sub(r"`([^`]+)`", r"<code>\1</code>", line)
                if not line or line == "---":
                    continue
                item = re.match(r"(?:[-*]|(\d+)\.)\s+(.*)", line)
                if item:
                    kind = "ol" if item[1] else "ul"
                    if tag != kind:
                        close()
                        tag = kind
                        out.append(f'<ol start="{item[1]}">' if item[1] else "<ul>")
                    out.append(f"<li>{item[2]}</li>")
                else:
                    close()
                    out.append(f"<h3>{line.lstrip('# ')}</h3>" if line.startswith("#") else f"<p>{line}</p>")
    close()
    return "".join(out)


def usage() -> list[float]:
    with SessionLocal() as db:
        return [c.at for c in db.query(AiCall).filter(AiCall.at > time.time() - 86400)]


def ask_ai(prompt: str, key: str, model: str) -> str:
    request = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        data=json.dumps({"contents": [{"parts": [{"text": prompt}]}],
                         "generationConfig": {"maxOutputTokens": 4096}}).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": key},
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        parts = json.load(response)["candidates"][0]["content"]["parts"]
    return "".join(p.get("text", "") for p in parts)


def generate(prompt: str) -> tuple[str, str]:
    if os.getenv("VERCEL"):
        return "AI is off on the public site", "Run the project on your computer to use AI. This protects the API key and bill."
    env = {**os.environ, **dotenv_values(".env")}
    if not env.get("GEMINI_API_KEY"):
        return "No API key yet", "Add `GEMINI_API_KEY` to your `.env` file. No AI call was made."
    if prompt in cache:
        return "Saved answer, no new API call", cache[prompt]
    if not lock.acquire(blocking=False):
        return "Please wait", "Another request is still running."
    try:
        calls = usage()
        if len(calls) >= DAILY_LIMIT:
            return "Daily limit reached", f"{DAILY_LIMIT} calls used in the last 24 hours."
        if calls and time.time() - max(calls) < COOLDOWN:
            return "Too fast", f"Wait {COOLDOWN} seconds between calls."
        with SessionLocal() as db:  # count before calling, so failures count too
            db.add(AiCall(at=time.time()))
            db.commit()
        cache[prompt] = ask_ai(prompt, env["GEMINI_API_KEY"],
                               env.get("GEMINI_MODEL", "gemini-3.5-flash-lite"))
        return "AI draft, review before use", cache[prompt]
    except Exception as error:
        code = getattr(error, "code", type(error).__name__)
        return "Request failed", f"Gemini did not answer (error {code}). No automatic retry."
    finally:
        lock.release()


def view(request: Request, **data):
    hours = [0] * 24  # real calls per hour, oldest first
    for at in usage():
        hours[23 - min(23, int((time.time() - at) // 3600))] += 1
    token = request.session.setdefault("csrf", secrets.token_hex(16))
    return page(request, "ai.html", csrf=token, left=max(DAILY_LIMIT - len(usage()), 0),
                limit=DAILY_LIMIT, max_input=MAX_INPUT, hours=hours, peak=max(hours + [1]),
                online=bool(os.getenv("VERCEL")), **data)


@router.get("/ai")
def ai_page(request: Request):
    if "user" not in request.session:
        return RedirectResponse("/login", 303)
    return view(request)


@router.post("/ai")
def ai_run(request: Request, tool: str = Form(""), text: str = Form(""), csrf: str = Form("")):
    if "user" not in request.session:
        return RedirectResponse("/login", 303)
    token = request.session.get("csrf")
    if not token or csrf != token or tool not in PROMPTS or not text.strip() or len(text) > MAX_INPUT:
        return RedirectResponse("/ai", 303)
    source, answer = generate(PROMPTS[tool] + text.strip())
    return view(request, tool=tool, text=text, source=source, result=to_html(answer))
~~~~

### FILE: app/routers/api_runner.py

~~~~
"""Runs the UI and API test files from the Dashboard. Only files in the tests folders can run."""
import ast, json, os, secrets, subprocess, sys, threading, time
from pathlib import Path
from xml.etree import ElementTree

from fastapi import APIRouter, Header, HTTPException, Request
from fastapi.responses import FileResponse

router = APIRouter(prefix="/quality/tests", include_in_schema=False)
SUITES = {"ui": Path("automation"), "api": Path("api_automation")}
REPORTS = SUITES["api"] / "reports"
HISTORY = REPORTS / "history.json"
lock = threading.Lock()
state = {"running": None, "results": {}, "error": ""}


def catalog():
    """Every tests/test_*.py file is a section, read fresh so new tests show up at once."""
    found = []
    for suite, root in SUITES.items():
        for file in sorted(root.glob("tests/test_*.py")):
            try:
                tree = ast.parse(file.read_text(encoding="utf-8"))
            except SyntaxError:
                continue
            tests = [{"name": n.name, "title": ast.get_docstring(n) or n.name[5:].replace("_", " ")}
                     for n in tree.body if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")]
            found.append({"id": f"{suite}:{file.stem[5:]}", "suite": suite, "name": file.stem[5:], "tests": tests})
    return found


def python_for(root: Path) -> str:
    for path in (root / ".venv" / "Scripts" / "python.exe", root / ".venv" / "bin" / "python"):
        if path.exists():
            return str(path.resolve())
    return sys.executable


def parse(xml: Path):
    rows = []
    for case in ElementTree.parse(xml).iter("testcase"):
        bad = case.find("failure")
        bad = case.find("error") if bad is None else bad
        rows.append({"name": case.get("name"), "time": round(float(case.get("time", 0)), 2),
                     "message": "" if bad is None else (bad.get("message") or "")[:300],
                     "status": "passed" if bad is None else "failed"})
    return rows


def execute(sections, base_url):
    try:
        for item in sections:
            suite, name = item["suite"], item["name"]
            root = SUITES[suite]
            out = root / "reports"
            out.mkdir(exist_ok=True)
            xml = out / f"{name}.xml"
            xml.unlink(missing_ok=True)
            state["running"] = item["id"]
            done = subprocess.run(
                [python_for(root), "-m", "pytest", "-c", str(root / "pytest.ini"), "--rootdir", str(root),
                 str(root / "tests" / f"test_{name}.py"), "-q", "-p", "no:cacheprovider",
                 f"--junitxml={xml}", f"--html={out / (name + '.html')}", "--self-contained-html"],
                env={**os.environ, "BASE_URL": base_url}, capture_output=True, text=True, timeout=240)
            if not xml.exists():
                hint = "UI tests need Playwright: run automation\\run.ps1 once. " if suite == "ui" else ""
                state["error"] = hint + (done.stdout + done.stderr)[-300:]
                continue
            rows = parse(xml)
            state["results"][item["id"]] = {"rows": rows, "at": time.strftime("%H:%M:%S")}
            past = json.loads(HISTORY.read_text()) if HISTORY.exists() else []
            passed = sum(r["status"] == "passed" for r in rows)
            past.append({"at": time.strftime("%d %b %H:%M"), "suite": suite, "section": name,
                         "passed": passed, "failed": len(rows) - passed})
            REPORTS.mkdir(exist_ok=True)
            HISTORY.write_text(json.dumps(past[-200:]))
    except Exception as error:
        state["error"] = str(error)[:400]
    finally:
        state["running"] = None
        lock.release()


def signed_in(request: Request):
    if "user" not in request.session:
        raise HTTPException(401, "Log in first")


@router.post("/run/{target}", status_code=202)
def run(target: str, request: Request, x_csrf: str = Header("")):
    signed_in(request)
    if os.getenv("VERCEL"):
        raise HTTPException(503, "Running tests works on your computer only")
    if not x_csrf or x_csrf != request.session.get("csrf"):
        raise HTTPException(403, "Refresh the page")
    chosen = [s for s in catalog() if target in (s["id"], s["suite"])]
    if not chosen:
        raise HTTPException(404, "Unknown test section")
    if not lock.acquire(blocking=False):
        raise HTTPException(409, "A run is already in progress")
    state.update(error="", running=target)
    threading.Thread(target=execute, args=(chosen, str(request.base_url).rstrip("/")), daemon=True).start()
    return {"started": target}


@router.get("/report/{suite}/{name}")
def report(suite: str, name: str, request: Request):
    signed_in(request)
    known = {s["id"] for s in catalog()}
    path = SUITES.get(suite, REPORTS) / "reports" / f"{name}.html"
    if f"{suite}:{name}" not in known or not path.exists():
        raise HTTPException(404, "Run this section first")
    return FileResponse(path)
~~~~

### FILE: app/routers/auth.py

~~~~
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel
from sqlalchemy.orm import Session
from ..auth import check_password, new_token, tokens
from ..database import get_db
from ..models import User

router = APIRouter(prefix="/api/auth", tags=["auth"])
bearer = HTTPBearer(auto_error=False)


class Login(BaseModel):
    username: str
    password: str


def require_token(cred: HTTPAuthorizationCredentials | None = Depends(bearer)) -> str:
    if not cred or cred.credentials not in tokens:
        raise HTTPException(401, "Not logged in")
    return cred.credentials


@router.post("/login")
def login(body: Login, db: Session = Depends(get_db)):
    user = db.query(User).filter_by(username=body.username).first()
    if not user or not check_password(body.password, user.password_hash):
        raise HTTPException(401, "Wrong username or password")
    return {"token": new_token(user.username)}


@router.post("/logout", status_code=204)
def logout(token: str = Depends(require_token)):
    tokens.pop(token, None)
~~~~

### FILE: app/routers/coverage.py

~~~~
"""Finds screens, controls and API routes, then checks whether any test mentions them."""
import re
from collections import Counter
from pathlib import Path


def read(*patterns):
    return "\n".join(f.read_text(encoding="utf-8") for p in patterns for f in sorted(Path().glob(p)))


def ui_features():
    html = Path("app/templates/hub.html").read_text(encoding="utf-8")
    html = html.split('<div class="card" id="mission"')[0]
    tests = read("automation/pages/*.py", "automation/tests/*.py")
    parts = re.split(r'{% (?:if|elif) section == "(\w+)" %}|{% (else) %}\n<h2>', html)
    screens = []
    for i in range(1, len(parts), 3):
        name = parts[i] or "widgets"
        ids = sorted({m.split("{")[0] for m in re.findall(r'data-testid="([^"]+)"', parts[i + 2])})
        items = []
        for test_id in filter(None, ids):
            prefix = test_id[:test_id.rfind("-") + 1]
            used = test_id in tests or bool(prefix) and f"{prefix}{{" in tests
            items.append({"name": test_id + ("…" if test_id.endswith("-") else ""), "covered": bool(used)})
        screens.append({"name": name, "items": items})
    return screens


def api_routes(app):
    source = read("api_automation/conftest.py", "api_automation/tests/*.py", "app/static/postman/*.json")
    source = re.sub(r"\{\{\w+\}\}|\{[^{}\n]*\['id'\][^{}\n]*\}|\{key\}|(?<=/)\d+", "*", source)
    routes = []
    for path, methods in app.openapi()["paths"].items():
        wanted = re.escape(re.sub(r"\{\w+\}", "*", path)) + r"""(?=["'?\\\s])"""
        routes.append({"name": f"{', '.join(m.upper() for m in methods)} {path}",
                       "covered": bool(re.search(wanted, source))})
    return routes


def live(people, leaves):
    return {"departments": Counter(e.department for e in people), "leave": Counter(x.status for x in leaves)}
~~~~

### FILE: app/routers/hrm_api.py

~~~~
"""REST API over the same data as the UI pages (hrm.db)."""
from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Employee, LeaveRequest
from .auth import require_token

router = APIRouter(prefix="/api", tags=["HRM API"], dependencies=[Depends(require_token)])


class EmployeeIn(BaseModel):
    first_name: str = Field(min_length=1, max_length=50)
    last_name: str = Field(min_length=1, max_length=50)
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+$", max_length=100)
    department: str = Field(min_length=1, max_length=40)
    job_title: str = Field(min_length=1, max_length=60)


class LeaveIn(BaseModel):
    employee_id: int
    start_date: date
    end_date: date
    reason: str = Field(min_length=1, max_length=200)


class Decision(BaseModel):
    status: Literal["approved", "rejected"]


def out(row):
    return {c.name: getattr(row, c.name) for c in row.__table__.columns}


def find(db, model, key):
    row = db.get(model, key)
    if not row:
        raise HTTPException(404, "Not found")
    return row


def save_employee(db, row, body):
    other = db.query(Employee).filter_by(email=body.email).first()
    if other and other.id != row.id:
        raise HTTPException(409, "Email already exists")
    for key, value in body.model_dump().items():
        setattr(row, key, value)
    db.add(row)
    db.commit()
    return out(row)


@router.get("/employees")
def employees(db: Session = Depends(get_db)):
    return [out(e) for e in db.query(Employee)]


@router.get("/employees/{key}")
def employee(key: int, db: Session = Depends(get_db)):
    return out(find(db, Employee, key))


@router.post("/employees", status_code=201)
def add_employee(body: EmployeeIn, db: Session = Depends(get_db)):
    return save_employee(db, Employee(), body)


@router.put("/employees/{key}")
def edit_employee(key: int, body: EmployeeIn, db: Session = Depends(get_db)):
    return save_employee(db, find(db, Employee, key), body)


@router.delete("/employees/{key}", status_code=204)
def remove_employee(key: int, db: Session = Depends(get_db)):
    row = find(db, Employee, key)
    db.query(LeaveRequest).filter_by(employee_id=key).delete()
    db.delete(row)
    db.commit()


@router.get("/leave")
def leave(db: Session = Depends(get_db)):
    return [out(x) for x in db.query(LeaveRequest)]


@router.post("/leave", status_code=201)
def add_leave(body: LeaveIn, db: Session = Depends(get_db)):
    find(db, Employee, body.employee_id)
    if body.end_date < body.start_date:
        raise HTTPException(422, "End date is before start date")
    row = LeaveRequest(**body.model_dump())
    db.add(row)
    db.commit()
    return out(row)


@router.patch("/leave/{key}")
def decide(key: int, body: Decision, db: Session = Depends(get_db)):
    row = find(db, LeaveRequest, key)
    row.status = body.status
    db.commit()
    return out(row)
~~~~

### FILE: app/routers/lab.py

~~~~
"""API testing lab: its own database (api_lab.db), tokens and routes."""
import hashlib
import hmac
import os
import secrets

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request, Response
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import create_engine, func, or_, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from ..database import DATA
from .pages import page

engine = create_engine(f"sqlite:///{DATA}api_lab.db", connect_args={"check_same_thread": False})
router = APIRouter()
SECRET = (os.getenv("SECRET_KEY") or secrets.token_hex(32)).encode()


def sign(value: str) -> str:
    """Signed tokens need no storage, so any server instance can check them."""
    return f"{value}.{hmac.new(SECRET, value.encode(), hashlib.sha256).hexdigest()}"


def valid(token: str) -> bool:
    return hmac.compare_digest(token.encode(), sign(token.split(".")[0]).encode())
API_KEY = "lab-key-123"
SEED = [("Maya", "Iyer", "QA", 52000), ("Noah", "Kim", "IT", 68000), ("Omar", "Ali", "HR", 47000),
        ("Priya", "Nair", "QA", 61000), ("Liam", "Fox", "Sales", 45000), ("Sara", "Diaz", "IT", 73000)]


class Base(DeclarativeBase):
    pass


class Staff(Base):
    __tablename__ = "staff"
    id: Mapped[int] = mapped_column(primary_key=True)
    first_name: Mapped[str]
    last_name: Mapped[str]
    email: Mapped[str] = mapped_column(unique=True)
    department: Mapped[str]
    salary: Mapped[int]


class Post(Base):
    __tablename__ = "posts"
    id: Mapped[int] = mapped_column(primary_key=True)
    employee_id: Mapped[int]
    title: Mapped[str]
    body: Mapped[str]


POSTS = [(1, "Release notes", "Version one is ready."), (1, "Test plan", "Smoke tests first."),
         (2, "Welcome", "Hello from IT."), (4, "Bug found", "The total is wrong.")]


def reset_data():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        db.add_all(Staff(first_name=f, last_name=l, department=d, salary=s,
                         email=f"{f.lower()}@lab.test") for f, l, d, s in SEED)
        db.add_all(Post(employee_id=e, title=t, body=b) for e, t, b in POSTS)
        db.commit()


Base.metadata.create_all(engine)
with Session(engine) as _db:
    empty = not _db.scalar(select(func.count(Staff.id)))
if empty:
    reset_data()


def db_session():
    with Session(engine) as db:
        yield db


class PostIn(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    employee_id: int = Field(ge=1)
    title: str = Field(min_length=1, max_length=80)
    body: str = Field(min_length=1, max_length=500)


class PostPatch(PostIn):
    employee_id: int = Field(None, ge=1)
    title: str = Field(None, min_length=1, max_length=80)
    body: str = Field(None, min_length=1, max_length=500)


class EmployeeIn(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    first_name: str = Field(min_length=1, max_length=50)
    last_name: str = Field(min_length=1, max_length=50)
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", max_length=100)
    department: str = Field(pattern="^(QA|IT|HR|Sales|Finance)$")
    salary: int = Field(ge=0, le=10_000_000)


class EmployeePatch(EmployeeIn):
    first_name: str = Field(None, min_length=1, max_length=50)
    last_name: str = Field(None, min_length=1, max_length=50)
    email: str = Field(None, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", max_length=100)
    department: str = Field(None, pattern="^(QA|IT|HR|Sales|Finance)$")
    salary: int = Field(None, ge=0, le=10_000_000)


class Credentials(BaseModel):
    username: str
    password: str


def auth(authorization: str = Header(""), x_api_key: str = Header("")):
    if x_api_key != API_KEY and not valid(authorization.removeprefix("Bearer ")):
        raise HTTPException(401, "Send a Bearer token or X-API-Key")


def find(emp_id: int, db: Session = Depends(db_session)) -> Staff:
    item = db.get(Staff, emp_id)
    if not item:
        raise HTTPException(404, "Employee not found")
    return item


def out(e: Staff):
    return {c.name: getattr(e, c.name) for c in Staff.__table__.columns}


def save(db: Session, item: Staff, data: dict):
    if "email" in data and db.scalar(select(Staff).where(Staff.email == data["email"], Staff.id != (item.id or 0))):
        raise HTTPException(409, "Email already exists")
    for key, value in data.items():
        setattr(item, key, value)
    item = db.merge(item)
    db.commit()
    return out(item)


@router.get("/api-testing", include_in_schema=False)
def lab_page(request: Request):
    return page(request, "api.html", key=API_KEY)


api = APIRouter(prefix="/api/lab", tags=["API lab"])


@api.post("/token")
def token(body: Credentials):
    if (body.username, body.password) != ("lab", "lab123"):
        raise HTTPException(401, "Wrong username or password")
    return {"token": sign(secrets.token_hex(16)), "type": "Bearer"}


@api.get("/employees")
def list_employees(response: Response, search: str = "", department: str = "",
                   sort: str = Query("id", pattern="^(id|first_name|salary)$"),
                   order: str = Query("asc", pattern="^(asc|desc)$"),
                   page_no: int = Query(1, alias="page", ge=1),
                   limit: int = Query(10, ge=1, le=50), db: Session = Depends(db_session)):
    q = select(Staff)
    if search:
        q = q.where(or_(Staff.first_name.icontains(search), Staff.last_name.icontains(search)))
    if department:
        q = q.where(Staff.department == department)
    total = db.scalar(select(func.count()).select_from(q.subquery()))
    column = getattr(Staff, sort)
    q = q.order_by(column.desc() if order == "desc" else column).offset((page_no - 1) * limit).limit(limit)
    response.headers["X-Total-Count"] = str(total)
    return {"total": total, "page": page_no, "limit": limit, "data": [out(e) for e in db.scalars(q)]}


@api.get("/employees/{emp_id}")
def get_employee(item: Staff = Depends(find)):
    return out(item)


@api.post("/employees", status_code=201, dependencies=[Depends(auth)])
def create(body: EmployeeIn, response: Response, db: Session = Depends(db_session)):
    result = save(db, Staff(), body.model_dump())
    response.headers["Location"] = f"/api/lab/employees/{result['id']}"
    return result


@api.put("/employees/{emp_id}", dependencies=[Depends(auth)])
def replace(body: EmployeeIn, item: Staff = Depends(find), db: Session = Depends(db_session)):
    return save(db, item, body.model_dump())


@api.patch("/employees/{emp_id}", dependencies=[Depends(auth)])
def update(body: EmployeePatch, item: Staff = Depends(find), db: Session = Depends(db_session)):
    data = body.model_dump(exclude_unset=True)
    if not data:
        raise HTTPException(400, "Nothing to update")
    return save(db, item, data)


@api.delete("/employees/{emp_id}", status_code=204, dependencies=[Depends(auth)])
def delete(item: Staff = Depends(find), db: Session = Depends(db_session)):
    db.delete(db.merge(item))
    db.commit()


@api.post("/reset", dependencies=[Depends(auth)])
def reset():
    reset_data()
    return {"message": "Data reset", "count": len(SEED)}


def find_post(post_id: int, db: Session = Depends(db_session)) -> Post:
    item = db.get(Post, post_id)
    if not item:
        raise HTTPException(404, "Post not found")
    return item


def save_post(db: Session, item: Post, data: dict):
    if "employee_id" in data and not db.get(Staff, data["employee_id"]):
        raise HTTPException(422, "No employee with that employee_id")
    for key, value in data.items():
        setattr(item, key, value)
    item = db.merge(item)
    db.commit()
    return {c.name: getattr(item, c.name) for c in Post.__table__.columns}


@api.get("/posts")
def list_posts(employee_id: int | None = None, search: str = "", db: Session = Depends(db_session)):
    q = select(Post)
    if employee_id:
        q = q.where(Post.employee_id == employee_id)
    if search:
        q = q.where(Post.title.icontains(search))
    return [{c.name: getattr(p, c.name) for c in Post.__table__.columns} for p in db.scalars(q)]


@api.get("/posts/{post_id}")
def get_post(item: Post = Depends(find_post)):
    return {c.name: getattr(item, c.name) for c in Post.__table__.columns}


@api.post("/posts", status_code=201, dependencies=[Depends(auth)])
def create_post(body: PostIn, db: Session = Depends(db_session)):
    return save_post(db, Post(), body.model_dump())


@api.put("/posts/{post_id}", dependencies=[Depends(auth)])
def replace_post(body: PostIn, item: Post = Depends(find_post), db: Session = Depends(db_session)):
    return save_post(db, item, body.model_dump())


@api.patch("/posts/{post_id}", dependencies=[Depends(auth)])
def update_post(body: PostPatch, item: Post = Depends(find_post), db: Session = Depends(db_session)):
    data = body.model_dump(exclude_unset=True)
    if not data:
        raise HTTPException(400, "Nothing to update")
    return save_post(db, item, data)


@api.delete("/posts/{post_id}", status_code=204, dependencies=[Depends(auth)])
def delete_post(item: Post = Depends(find_post), db: Session = Depends(db_session)):
    db.delete(db.merge(item))
    db.commit()


# ---- Deliberate API defects. Do not fix: tests are meant to fail here. ----
@api.get("/buggy/employees")
def bug_list(department: str = "", order: str = "asc", db: Session = Depends(db_session)):
    rows = [out(e) for e in db.scalars(select(Staff).order_by(Staff.salary))]  # ignores order
    return {"total": len(rows) + 1, "data": rows}  # wrong total, ignores department


@api.get("/buggy/employees/{emp_id}")
def bug_get(emp_id: int, db: Session = Depends(db_session)):
    item = db.get(Staff, emp_id)
    return {**out(item), "salary": str(item.salary)} if item else None  # string salary, 200 for missing


@api.post("/buggy/employees", status_code=200)  # should be 201
def bug_create(body: dict):
    return {"id": 999, **body}  # no validation


@api.delete("/buggy/employees/{emp_id}", status_code=200)  # should be 204 and delete
def bug_delete(emp_id: int):
    return {"message": "Deleted"}


router.include_router(api)
~~~~

### FILE: app/routers/pages.py

~~~~
import json
import time
from xml.etree import ElementTree
from datetime import date
from pathlib import Path
from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from ..auth import check_password
from ..database import get_db
from ..models import Employee, LeaveRequest, User

router = APIRouter(include_in_schema=False)
templates = Jinja2Templates(directory="app/templates")


def site():
    """Owner details for the footer. Only https links are shown."""
    try:
        data = json.loads(Path("app/site.json").read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        data = {}
    return {k: v if k == "name" or str(v).startswith("https://") else "" for k, v in data.items()}


templates.env.globals["site"] = site

SAMPLE_PEOPLE = [("Aarav", "Sharma", "QA", "Test Engineer"), ("Meera", "Kapoor", "HR", "HR Executive"),
                 ("Kabir", "Singh", "IT", "Developer"), ("Isha", "Verma", "Sales", "Sales Lead"),
                 ("Rohan", "Das", "Finance", "Accountant"), ("Nisha", "Paul", "QA", "SDET")]

SECTIONS = {"employees": "Employees", "leave": "Leave", "forms": "Form controls",
            "actions": "Clicks and alerts", "widgets": "Advanced widgets",
            "bugs": "Bugs and defects"}


def page(request, name, status=200, **data):
    return templates.TemplateResponse(request, name, data, status_code=status)


def go(url):
    return RedirectResponse(url, 303)


@router.get("/")
def home(request: Request):
    return page(request, "home.html")


@router.get("/login")
def login_form(request: Request):
    if "user" in request.session:
        return go("/automation/employees")
    return page(request, "login.html")


FAILS: list[float] = []  # recent wrong passwords


@router.post("/login")
def login(request: Request, username: str = Form(""), password: str = Form(""),
          db: Session = Depends(get_db)):
    FAILS[:] = [t for t in FAILS if time.time() - t < 60]
    if len(FAILS) >= 10:
        return page(request, "login.html", 429, error="Too many attempts. Wait one minute.")
    user = db.query(User).filter_by(username=username).first()
    if not user or not check_password(password, user.password_hash):
        FAILS.append(time.time())
        return page(request, "login.html", 401, error="Wrong username or password.")
    request.session["user"] = user.username
    return go("/automation/employees")


@router.get("/logout")
def logout(request: Request):
    request.session.clear()
    return go("/login")


@router.get("/dashboard")
@router.get("/automation")
@router.get("/employees")
def shortcut():
    return go("/automation/employees")


@router.get("/leave")
def leave_shortcut():
    return go("/automation/leave")


@router.get("/automation/{section}")
def hub(request: Request, section: str, q: str = "", edit: int = 0, msg: str = "",
        db: Session = Depends(get_db)):
    if "user" not in request.session:
        return go("/login")
    if section not in SECTIONS:
        return go("/automation/employees")
    people = db.query(Employee).all()
    shown = [e for e in people
             if q.lower() in f"{e.first_name} {e.last_name} {e.department}".lower()]
    return page(request, "hub.html", section=section, sections=SECTIONS, q=q, msg=msg,
                employees=shown, names={e.id: f"{e.first_name} {e.last_name}" for e in people},
                editing=db.get(Employee, edit) if edit else None,
                leaves=db.query(LeaveRequest).all())


@router.post("/automation/employees")
def save_employee(request: Request, id: int = Form(0), first_name: str = Form(...),
                  last_name: str = Form(...), email: str = Form(...),
                  department: str = Form(...), job_title: str = Form(...),
                  custom_department: str = Form(""),
                  db: Session = Depends(get_db)):
    if "user" not in request.session:
        return go("/login")
    other = db.query(Employee).filter_by(email=email).first()
    if other and other.id != id:
        return go("/automation/employees?msg=Email already exists")
    e = db.get(Employee, id) if id else Employee()
    if not e:
        return go("/automation/employees?msg=Employee not found")
    e.first_name, e.last_name, e.email = first_name, last_name, email
    e.department, e.job_title = custom_department.strip() or department, job_title
    db.add(e)
    db.commit()
    return go("/automation/employees?msg=Employee saved")


def add_sample_people(db: Session) -> int:
    added = 0
    for first, last, dept, title in SAMPLE_PEOPLE:
        email = f"{first}.{last}@sample.test".lower()
        if not db.query(Employee).filter_by(email=email).first():
            db.add(Employee(first_name=first, last_name=last, email=email,
                            department=dept, job_title=title))
            added += 1
    db.commit()
    return added


@router.post("/automation/employees/sample")
def sample_employees(request: Request, db: Session = Depends(get_db)):
    if "user" not in request.session:
        return go("/login")
    return go(f"/automation/employees?msg={add_sample_people(db)} sample employees added")


@router.post("/automation/leave/sample")
def sample_leave(request: Request, db: Session = Depends(get_db)):
    if "user" not in request.session:
        return go("/login")
    if not db.query(Employee).first():
        add_sample_people(db)
    people = db.query(Employee).limit(5).all()
    reasons = ["Family function", "Medical appointment", "Vacation", "Exam", "Personal work"]
    for i, (person, reason) in enumerate(zip(people, reasons)):
        if not db.query(LeaveRequest).filter_by(employee_id=person.id, reason=reason).first():
            db.add(LeaveRequest(employee_id=person.id, reason=reason,
                                start_date=date(2027, 1, 4 + i), end_date=date(2027, 1, 5 + i)))
    db.commit()
    return go("/automation/leave?msg=Sample leave requests loaded")


@router.post("/automation/employees/{emp_id}/delete")
def delete_employee(request: Request, emp_id: int, db: Session = Depends(get_db)):
    if "user" not in request.session:
        return go("/login")
    db.query(LeaveRequest).filter_by(employee_id=emp_id).delete()
    db.query(Employee).filter_by(id=emp_id).delete()
    db.commit()
    return go("/automation/employees?msg=Employee deleted")


@router.post("/automation/leave")
def add_leave(request: Request, employee_id: int = Form(...), start_date: date = Form(...),
              end_date: date = Form(...), reason: str = Form(...),
              db: Session = Depends(get_db)):
    if "user" not in request.session:
        return go("/login")
    if end_date < start_date:
        return go("/automation/leave?msg=End date is before start date")
    db.add(LeaveRequest(employee_id=employee_id, start_date=start_date,
                        end_date=end_date, reason=reason))
    db.commit()
    return go("/automation/leave?msg=Leave requested")


@router.post("/automation/leave/{leave_id}/{status}")
def set_leave(request: Request, leave_id: int, status: str, db: Session = Depends(get_db)):
    if "user" not in request.session:
        return go("/login")
    item = db.get(LeaveRequest, leave_id)
    if item and status in ("approved", "rejected"):
        item.status = status
        db.commit()
    return go("/automation/leave?msg=Leave updated")


@router.get("/documentation")
def documentation(request: Request):
    return page(request, "documentation.html")


def read_results(path: Path):
    """Turn a JUnit XML report into rows for the framework page."""
    rows = []
    for case in ElementTree.parse(path).iter("testcase"):
        failed = case.find("failure") is not None or case.find("error") is not None
        rows.append({"name": case.get("name"), "file": case.get("classname", "").split(".")[-1],
                     "time": round(float(case.get("time", 0)), 1), "status": "failed" if failed else "passed",
                     "planted": "planted" in case.get("classname", "")})
    return rows


def framework_data():
    """Framework code and the latest UI results (local run, else the saved one)."""
    data = json.loads(Path("app/framework.json").read_text(encoding="utf-8"))
    live = Path("automation/reports/junit.xml")
    if live.exists():
        try:
            data["results"] = read_results(live)
        except ElementTree.ParseError:
            pass
    data["has_report"] = Path("automation/reports/report.html").exists()
    return data


@router.get("/framework")
def framework():
    return go("/quality#framework")


@router.get("/framework/report")
def framework_report(request: Request):
    report = Path("automation/reports/report.html")
    if "user" not in request.session:
        return go("/login")
    return FileResponse(report) if report.exists() else go("/quality#framework")


@router.get("/future")
def future():
    return go("/")
~~~~

### FILE: app/routers/quality.py

~~~~
"""Quality dashboard: run history, a small bounded load test and downloads."""
import csv, io, json, os, secrets, threading, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from fastapi.responses import Response
from pydantic import BaseModel, Field

from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Employee, LeaveRequest
from . import api_runner, coverage
from .pages import framework_data, page, read_results

router = APIRouter(prefix="/quality", include_in_schema=False)
LOAD_FILE = api_runner.REPORTS / "load.json"
RUNS_FILE = api_runner.REPORTS / "load_runs.json"
TARGET = "/api/lab/employees"  # fixed, read only, this app only
busy = threading.Lock()
load = {"running": False, "points": [], "total": 0, "seconds": 0}


class LoadIn(BaseModel):
    users: int = Field(5, ge=1, le=20)
    requests: int = Field(50, ge=10, le=200)


def read_json(path, default):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def collect():
    history = read_json(api_runner.HISTORY, [])
    result = load if load["points"] else read_json(LOAD_FILE, load)
    runs = read_json(RUNS_FILE, [])
    source = "Live data from this computer"
    if not history and not result["points"]:
        saved = read_json("app/quality_snapshot.json", {})
        history, result = saved.get("history", []), saved.get("load", load)
        runs = saved.get("load_runs", [])
        source = f"Recorded sample run, {saved.get('date', 'no date')}. Run tests locally for live data."
    return {"history": history[-40:], "load": {**result, "running": load["running"]}, "load_runs": runs[-10:],
            "ui": ui_results(), "source": source, "running": api_runner.state["running"]}


def ui_results():
    """Newest result per UI file: dashboard runs, else run.ps1, else the saved snapshot."""
    base = read_json("app/framework.json", {}).get("results", [])
    junit = Path("automation/reports/junit.xml")
    if junit.exists():
        base = read_results(junit)
    files = {r["file"]: [] for r in base}
    for r in base:
        files[r["file"]].append(r)
    for xml in sorted(Path("automation/reports").glob("*.xml")):
        if xml.name != "junit.xml" and (not junit.exists() or xml.stat().st_mtime >= junit.stat().st_mtime):
            name = f"test_{xml.stem}"
            files[name] = [{**r, "file": name, "planted": "planted" in name} for r in api_runner.parse(xml)]
    return [r for rows in files.values() for r in rows]


def run_load(url, users, total):
    def hit(_):
        start = time.perf_counter()
        try:
            with urllib.request.urlopen(url, timeout=10) as response:
                response.read()
                ok = response.status == 200
        except OSError:
            ok = False
        load["points"].append({"ms": round((time.perf_counter() - start) * 1000, 1), "ok": ok})

    try:
        began = time.perf_counter()
        with ThreadPoolExecutor(users) as pool:
            for _ in pool.map(hit, range(total)):
                load["seconds"] = round(time.perf_counter() - began, 2)
        api_runner.REPORTS.mkdir(exist_ok=True)
        LOAD_FILE.write_text(json.dumps({**load, "running": False, "users": users}))
        ms = sorted(p["ms"] for p in load["points"])
        past = read_json(RUNS_FILE, [])
        past.append({"at": time.strftime("%d %b %H:%M"), "users": users, "requests": total,
                     "p50": ms[len(ms) // 2], "p95": ms[min(len(ms) - 1, int(len(ms) * .95))],
                     "rps": round(total / max(load["seconds"], .01)),
                     "errors": sum(not p["ok"] for p in load["points"])})
        RUNS_FILE.write_text(json.dumps(past[-20:]))
    finally:
        load["running"] = False
        busy.release()


@router.get("")
def dashboard(request: Request):
    return page(request, "quality.html", **framework_data())


@router.get("/data")
def data(request: Request, db: Session = Depends(get_db)):
    people, leaves = db.query(Employee).all(), db.query(LeaveRequest).all()
    token = request.session.setdefault("csrf", secrets.token_hex(16)) if "user" in request.session else ""
    return {**collect(), "csrf": token, "catalog": api_runner.catalog(), "results": api_runner.state["results"],
            "error": api_runner.state["error"], "live": coverage.live(people, leaves),
            "coverage": {"ui": coverage.ui_features(), "api": coverage.api_routes(request.app)}}


@router.post("/load", status_code=202)
def start_load(body: LoadIn, request: Request, x_csrf: str = Header("")):
    if os.getenv("VERCEL"):
        raise HTTPException(503, "Load tests run on your computer only")
    if "user" not in request.session or not x_csrf or x_csrf != request.session.get("csrf"):
        raise HTTPException(401, "Log in and refresh the page")
    if not busy.acquire(blocking=False):
        raise HTTPException(409, "A load test is already running")
    load.update(running=True, points=[], total=body.requests, seconds=0)
    url = str(request.base_url).rstrip("/") + TARGET
    threading.Thread(target=run_load, args=(url, body.users, body.requests), daemon=True).start()
    return {"started": True}


@router.get("/report.{kind}")
def report(kind: str):
    found = collect()
    headers = {"Content-Disposition": f'attachment; filename="quality-report.{kind}"'}
    if kind == "json":
        return Response(json.dumps(found, indent=2), media_type="application/json", headers=headers)
    if kind == "csv":
        out = io.StringIO()
        sheet = csv.writer(out)
        sheet.writerow(["type", "name", "result", "value"])
        sheet.writerows(["api run", f"{r['at']} {r['section']}", f"{r['passed']} passed", f"{r['failed']} failed"] for r in found["history"])
        sheet.writerows(["ui test", r["name"], r["status"], r["time"]] for r in found["ui"])
        sheet.writerows(["load request", i, "ok" if p["ok"] else "error", p["ms"]] for i, p in enumerate(found["load"]["points"], 1))
        return Response(out.getvalue(), media_type="text/csv", headers=headers)
    raise HTTPException(404, "Unknown format")
~~~~

### FILE: app/seed.py

~~~~
from .auth import hash_password
from .database import Base, SessionLocal, engine
from .models import Employee, User

PEOPLE = [("Asha", "Rao", "QA", "Tester"), ("Ben", "Cole", "HR", "Recruiter"),
          ("Chen", "Li", "IT", "Developer"), ("Dina", "Shah", "Sales", "Executive"),
          ("Evan", "Moss", "Finance", "Analyst")]


def seed():
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        if db.query(User).first():
            return
        db.add(User(username="admin", password_hash=hash_password("admin123")))
        for first, last, dept, title in PEOPLE:
            db.add(Employee(first_name=first, last_name=last, department=dept,
                            job_title=title, email=f"{first.lower()}@example.com"))
        db.commit()
~~~~

### FILE: app/static/css/app.css

~~~~
:root{color-scheme:light dark;--bg:#f7f8fc;--card:#fff;--ink:#171a2b;--muted:#5d637e;--line:#e3e5f0;--brand:#5146e5;--brand2:#8b3ff0;--soft:#efeefd;--code:#282c34;--shadow:0 1px 2px #1a1c4010,0 12px 32px #1a1c400d}
@media(prefers-color-scheme:dark){:root{--bg:#0f1120;--card:#181b2e;--ink:#eceefa;--muted:#a3a8c4;--line:#2b2f49;--brand:#7c72ff;--brand2:#a866ff;--soft:#26254a;--code:#0a0c16;--shadow:none}}
*{box-sizing:border-box}
body{margin:0;font:15.5px/1.65 "Plus Jakarta Sans","Segoe UI",sans-serif;background:radial-gradient(60rem 28rem at 50% -8rem,var(--soft),transparent) var(--bg);color:var(--ink);min-height:100vh}
nav{position:sticky;top:0;z-index:5;display:flex;flex-wrap:wrap;align-items:center;gap:.25rem;padding:.7rem 1.5rem;background:color-mix(in srgb,var(--card) 80%,transparent);backdrop-filter:blur(14px);border-bottom:1px solid var(--line)}
.brand{font-weight:800;margin-right:auto;background:linear-gradient(90deg,var(--brand),var(--brand2));-webkit-background-clip:text;color:transparent;font-size:1.15rem}
nav a{color:var(--muted);text-decoration:none;font-weight:600;padding:.4rem .85rem;border-radius:99px}
nav a:hover,nav a.on{background:var(--soft);color:var(--brand)}
main{max-width:72rem;margin:auto;padding:3rem 1.25rem}
a{color:var(--brand)}
h1{font-size:clamp(1.9rem,4.5vw,3rem);line-height:1.12;letter-spacing:-.035em;margin:0 0 .75rem}
h2{font-size:1.2rem;letter-spacing:-.015em;margin:1.75rem 0 .75rem}
p{color:var(--muted)}
.hero{text-align:center;max-width:44rem;margin:1rem auto 3rem}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(18rem,1fr));gap:1.25rem;margin:1.5rem 0}
.card,aside,section,fieldset,.box,dialog{background:var(--card);color:var(--ink);border:1px solid var(--line);border-radius:18px}
.card,section{padding:1.75rem;box-shadow:var(--shadow)}
.card{text-decoration:none}.card h2{margin-top:0}
a.card{transition:transform .2s,border-color .2s}a.card:hover{transform:translateY(-3px);border-color:var(--brand)}
form{display:grid;gap:1rem;max-width:22rem}form.card{max-width:none;align-content:start}
label{font-weight:600;font-size:.92rem}
input,select,textarea{display:block;width:100%;margin-top:.3rem;padding:.7rem .85rem;font:inherit;background:var(--bg);color:var(--ink);border:1px solid var(--line);border-radius:12px}
input[type=checkbox],input[type=radio]{display:inline;width:auto;accent-color:var(--brand)}
input[type=range]{padding:0;accent-color:var(--brand)}
:focus-visible{outline:3px solid color-mix(in srgb,var(--brand) 55%,transparent);outline-offset:2px}
button,.button{display:inline-block;font:600 .95rem inherit;font-family:inherit;color:#fff;background:linear-gradient(135deg,var(--brand),var(--brand2));border:0;border-radius:12px;padding:.7rem 1.2rem;text-decoration:none;cursor:pointer}
button:hover,.button:hover{filter:brightness(1.1)}button:disabled{opacity:.45;cursor:not-allowed}
code{font-family:"JetBrains Mono",Consolas,monospace;font-size:.88em;background:var(--soft);padding:.12rem .35rem;border-radius:6px}
.pill{display:inline-block;background:var(--soft);color:var(--brand);border-radius:99px;padding:.2rem .85rem;font-size:.85rem;font-weight:600}
.answer{max-width:54rem;margin:2rem auto}
.answer h3{font-size:1.15rem;margin:1.75rem 0 .5rem;padding-bottom:.4rem;border-bottom:1px solid var(--line)}
.answer p,.answer li{color:var(--ink);margin:.45rem 0}.answer li::marker{color:var(--brand)}
.code{margin:1rem 0;border-radius:14px;overflow:hidden;background:var(--code);color:#dfe3ee}
.code header{display:flex;justify-content:space-between;align-items:center;padding:.4rem .5rem .4rem 1rem;border-bottom:1px solid #ffffff1a;font-size:.82rem}
.code pre{margin:0;overflow:auto;padding:1rem}.code pre code{background:none;padding:0}
.code .copy{padding:.25rem .8rem;font-size:.8rem;background:#ffffff1f}
.error{color:#e5484d}
.scroll{overflow-x:auto;border:1px solid var(--line);border-radius:14px}
table{width:100%;border-collapse:collapse}
th,td{text-align:left;padding:.8rem;border-bottom:1px solid var(--line)}th{background:var(--soft)}tbody tr:hover{background:var(--soft)}
.hub{display:flex;gap:1.25rem;align-items:flex-start}
aside{display:grid;gap:.25rem;min-width:13rem;padding:.75rem;position:sticky;top:5rem}
aside a{padding:.6rem .85rem;border-radius:12px;text-decoration:none;color:var(--muted);font-weight:600}
aside a.on{background:var(--soft);color:var(--brand)}
section{flex:1;min-width:0}
.row{display:flex;flex-wrap:wrap;gap:.6rem;align-items:center;max-width:none}.row input{width:auto;margin:0}
.grid{grid-template-columns:repeat(auto-fit,minmax(14rem,1fr));max-width:none;margin-bottom:1.5rem}
.box{border:2px dashed var(--line);padding:1rem}.long{height:8rem;overflow:auto}
.msg{padding:.75rem 1rem;border-radius:12px;background:#22a06b22;color:var(--ink)}
.tip span{display:none;margin-left:1rem;background:var(--ink);color:var(--bg);padding:.2rem .6rem;border-radius:8px}.tip:hover span,.tip:focus span{display:inline}
.toast{position:fixed;right:1rem;bottom:1rem;background:var(--ink);color:var(--bg);padding:1rem 1.25rem;border-radius:12px}
dialog{padding:1.5rem}iframe{width:100%;background:#fff;border:1px solid var(--line);border-radius:12px}
@media(max-width:46rem){.hub{flex-direction:column;align-items:stretch}aside{position:static}nav{position:static}}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}
body{display:flex;flex-direction:column}main{width:100%;flex:1}
footer{background:var(--card);border-top:1px solid var(--line);padding:3rem 1.25rem 1.5rem}
.cols,.bottom{max-width:69.5rem;margin:auto}
.cols{display:grid;grid-template-columns:2fr repeat(4,1fr);gap:2rem}
footer h4{margin:0 0 .6rem}footer .cols a{display:block;padding:.2rem 0;color:var(--muted);text-decoration:none}footer a:hover{text-decoration:underline}
.bottom{display:flex;flex-wrap:wrap;justify-content:space-between;gap:1rem;margin-top:2rem;padding-top:1.25rem;border-top:1px solid var(--line);color:var(--muted);font-size:.88rem}
@media(max-width:46rem){.cols{grid-template-columns:1fr 1fr}}
.bottom{align-items:center}.bottom .row{gap:1rem}
.answer pre:not(.mermaid){overflow:auto;max-height:28rem;background:var(--code);color:#dfe3ee;padding:1rem;border-radius:12px}
.answer pre code{background:none;padding:0}
.card>.code,main>.code pre{margin:0}
#season{position:fixed;inset:0;pointer-events:none;z-index:4}
#season-hint{position:fixed;left:.75rem;bottom:.75rem;z-index:6;pointer-events:none;background:var(--card);border:1px solid var(--line);border-radius:99px;padding:.2rem .8rem;font-size:.8rem}
#season-hint[hidden]{display:none}
.theme{position:relative}
.theme summary{list-style:none;cursor:pointer;font-weight:600;color:var(--brand);background:var(--soft);padding:.4rem .9rem;border-radius:99px}
.theme summary::-webkit-details-marker{display:none}
#theme-menu{position:absolute;right:0;top:calc(100% + .5rem);display:grid;gap:.2rem;min-width:11rem;padding:.4rem;background:var(--card);border:1px solid var(--line);border-radius:14px;box-shadow:0 12px 32px #1a1c4026}
#theme-menu button{background:none;color:var(--ink);text-align:left;padding:.5rem .8rem}
#theme-menu button:hover{background:var(--soft);color:var(--brand)}
#theme-menu button[aria-pressed=true]{background:linear-gradient(135deg,var(--brand),var(--brand2));color:#fff}
@media(max-width:46rem){#theme-menu{left:0;right:auto}}
.story{display:grid;grid-template-columns:1fr 1fr;gap:3rem;align-items:center;margin:5rem 0}
.story:nth-of-type(odd) .scene{order:2}
.story.wait{opacity:0;transform:translateY(40px);transition:.7s}.story.wait.in{opacity:1;transform:none}
.scene{perspective:900px;padding:1rem}
.screen{transform:rotateY(10deg) rotateX(4deg);transition:transform .2s;background:var(--card);border:1px solid var(--line);border-radius:20px;padding:1.25rem;box-shadow:0 30px 60px #2b27703d;display:grid;gap:.7rem}
.story:nth-of-type(odd) .screen{transform:rotateY(-10deg) rotateX(4deg)}
.dots i{display:inline-block;width:10px;height:10px;border-radius:50%;background:var(--brand2);margin-right:6px;opacity:.6}
.line{background:var(--soft);border-radius:10px;padding:.7rem 1rem;font:600 .9rem "JetBrains Mono",monospace}
.line:nth-child(3){background:linear-gradient(135deg,var(--brand),var(--brand2));color:#fff}
@media(max-width:46rem){.story{grid-template-columns:1fr;gap:1rem;margin:3rem 0}.story .scene{order:0!important}}
#season-hint{pointer-events:auto;display:flex;align-items:center;gap:.5rem}
#season-hint[hidden]{display:none}
#hint-close{padding:0 .4rem;background:none;color:var(--muted)}
.stat{text-align:center}
.ring{width:9rem;height:9rem;margin:auto;border-radius:50%;display:grid;place-items:center;background:radial-gradient(var(--card) 58%,transparent 59%),conic-gradient(var(--brand) calc(var(--p)*1%),var(--soft) 0)}
.ring b{font-size:2rem}
.bars{display:flex;align-items:flex-end;gap:3px;height:8rem;border-bottom:1px solid var(--line)}
.bars i{flex:1;min-height:3px;background:linear-gradient(var(--brand2),var(--brand));border-radius:4px 4px 0 0;animation:grow .8s ease-out;transform-origin:bottom}
@keyframes grow{from{transform:scaleY(0)}}
.tab{background:var(--soft);color:var(--brand)}.tab[aria-pressed=true]{background:linear-gradient(135deg,var(--brand),var(--brand2));color:#fff}
.flow{display:grid;grid-template-columns:repeat(auto-fit,minmax(11rem,1fr));gap:.75rem}
form[hidden]{display:none}
@media(prefers-reduced-motion:reduce){.bars i{animation:none}}
nav{flex-wrap:nowrap;overflow:visible;gap:.15rem}
nav a{font-size:.88rem;padding:.3rem .65rem;white-space:nowrap}
@media(max-width:46rem){nav{flex-wrap:wrap}.brand{width:100%}}
.stories{margin-top:3rem}
.login{display:grid;grid-template-columns:1fr 1fr;gap:3rem;align-items:center}
.steps{display:flex;flex-wrap:wrap;gap:.5rem;justify-content:center}
.steps button{background:var(--soft);color:var(--brand)}.steps button[aria-pressed=true]{background:linear-gradient(135deg,var(--brand),var(--brand2));color:#fff}
.progress{height:6px;background:var(--soft);border-radius:9px;margin:1rem 0 2rem}.progress i{display:block;height:100%;border-radius:9px;background:linear-gradient(90deg,var(--brand),var(--brand2));transition:width .4s}
.journey{text-align:center;margin-bottom:3rem}.journey[hidden]{display:none}
div.card,a.card{transition:transform .2s,border-color .2s}
@media(max-width:46rem){.login{grid-template-columns:1fr}}
nav a{font-size:.84rem;padding:.3rem .55rem}
@media(max-width:62rem){nav{flex-wrap:wrap}.brand{width:100%}}
body.loading{cursor:progress}
body.loading nav{box-shadow:0 3px 0 var(--brand)}
[data-season=christmas] body{touch-action:pan-y;user-select:auto}
.suites{display:grid;gap:1rem;margin:1.25rem 0}
.suite{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:1.25rem 1.5rem;box-shadow:var(--shadow)}
.suite-head{display:flex;flex-wrap:wrap;align-items:center;gap:1rem;margin-bottom:.75rem}
.suite-head>div{margin-right:auto}.suite-head h3{margin:0;text-transform:capitalize;font-size:1.15rem}.suite-head small{color:var(--muted)}
.suite details{margin-bottom:.5rem}.suite summary{cursor:pointer;color:var(--brand);font-weight:600}
.case{display:grid;grid-template-columns:5.5rem minmax(0,1fr) 4rem;gap:.25rem 1rem;align-items:center;padding:.65rem 0;border-top:1px solid var(--line)}
.case small{text-align:right;color:var(--muted)}.case code{grid-column:2/-1;overflow-wrap:anywhere}
.badge{text-align:center;text-transform:capitalize;font-size:.8rem;font-weight:700;border-radius:99px;padding:.15rem 0;background:var(--soft);color:var(--muted)}
.badge.passed{background:#22b57326;color:#178a55}.badge.failed{background:#ef4d6726;color:#d93654}
.login-card{max-width:26rem;margin:auto}.login-card form{max-width:none}
.chips{margin:.75rem 0}.chip{background:var(--soft);color:var(--brand);padding:.35rem .8rem;font-size:.85rem}
#play label{display:block;margin:.6rem 0}#play .code pre{max-height:20rem;overflow:auto}
.task{display:flex;gap:.6rem;align-items:center;padding:.4rem 0;font-weight:500}
.kpis-home{display:grid;grid-template-columns:repeat(auto-fit,minmax(11rem,1fr));gap:1rem;text-align:center;margin-bottom:3rem}
#starter,#quiz{margin-bottom:3rem}
.road{list-style:none;padding:0;max-width:44rem;margin:0 auto 3rem;counter-reset:r}
.road li{position:relative;padding:0 0 1rem 3.5rem;counter-increment:r}
.road li::before{content:counter(r);position:absolute;left:0;top:.8rem;width:2.4rem;height:2.4rem;border-radius:50%;display:grid;place-items:center;color:#fff;font-weight:700;background:linear-gradient(135deg,var(--brand),var(--brand2))}
.road li::after{content:"";position:absolute;left:1.15rem;top:3.3rem;bottom:0;width:2px;background:var(--line)}.road li:last-child::after{display:none}
.road a{display:grid;padding:1rem 1.25rem}.road span{color:var(--muted)}
.faq{max-width:44rem;margin:.6rem auto;padding:1rem 1.25rem}.faq summary{cursor:pointer;font-weight:700}
/* header: same width as the content, larger */
nav{min-height:4.5rem;gap:.35rem;padding:.75rem max(1.25rem,calc((100% - 69.5rem)/2))}
nav .brand{font-size:1.5rem}
nav a{font-size:1rem;font-weight:600;padding:.55rem .85rem}
.theme summary{font-size:1rem;padding:.55rem 1.1rem}
@media(max-width:66rem){nav{flex-wrap:wrap}.brand{width:100%}}
/* breathing room */
[data-pane]>*+*{margin-top:1.75rem}
[data-pane] .flow{margin-bottom:1.75rem}
[data-pane] .flow .card{padding:1.25rem}
[data-pane] .card+.card,[data-pane] .cards+h2{margin-top:1.75rem}
#starter,#quiz{padding:2rem}
#starter .steps,#quiz .steps{gap:1rem;margin:0 0 1.5rem}
#starter .steps button,#quiz .steps button{padding:.7rem 1.4rem}
#starter .code{margin:0}
#quiz #q-note{margin:.5rem 0 1rem}
~~~~

### FILE: app/static/css/hub.css

~~~~
.hub{display:grid;grid-template-columns:15rem minmax(0,1fr);gap:1.5rem;align-items:start}
.hub aside{position:sticky;top:5.75rem;display:grid;gap:.35rem;min-width:0;padding:.9rem}
.hub aside a{display:flex;align-items:center;min-height:2.75rem;padding:0 1rem;border-radius:12px}
.hub aside a:hover{background:var(--soft);color:var(--brand)}
.hub aside a.on{background:linear-gradient(135deg,var(--brand),var(--brand2));color:#fff}
.hub aside a:last-child{margin-top:.6rem;border-top:1px solid var(--line);border-radius:0}
.hub section{padding:2rem;border-radius:22px;min-width:0}
.hub h1{font-size:2rem;margin:0 0 1.25rem;padding-bottom:1rem;border-bottom:1px solid var(--line)}
.hub h2{font-size:1.1rem;margin:1.75rem 0 .75rem}
.hub input:not([type=checkbox]):not([type=radio]):not([type=range]):not([type=file]),.hub select:not([multiple]){height:2.9rem}
.hub input[type=file]{padding:.5rem}
.hub button,.hub .button{display:inline-flex;align-items:center;justify-content:center;height:2.75rem;padding:0 1.25rem;white-space:nowrap}
.hub .toolbar{display:flex;flex-wrap:wrap;align-items:center;gap:.75rem;max-width:none;margin-bottom:.75rem}
.hub .toolbar input{flex:1;min-width:12rem;width:auto;margin:0}
.hub .tools{display:flex;justify-content:flex-end;max-width:none;margin-bottom:.5rem}
.hub .tools button{background:var(--soft);color:var(--brand)}
.hub form.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(15rem,1fr));gap:1.1rem;align-items:start;max-width:none;margin:0 0 1.5rem;padding:1.25rem;background:var(--bg);border:1px solid var(--line);border-radius:18px}
.hub form.grid label{display:block;min-width:0}
.hub form.grid input,.hub form.grid select,.hub form.grid textarea{background:var(--card)}
.hub form.grid input[type=checkbox],.hub form.grid input[type=radio]{width:1.1rem;height:1.1rem;margin:0}
.hub form.grid>button{align-self:end;width:100%;height:2.9rem}
.hub fieldset{display:grid;gap:.6rem;align-content:start;margin:0;padding:.75rem 1rem 1rem}
.hub fieldset label,.hub .card label:not(.task){display:flex;align-items:center;gap:.6rem}
.hub table th,.hub table td{vertical-align:middle;padding:.8rem 1rem}
.hub th button{height:2rem;padding:0 .75rem;font-size:.85rem}
.hub .actions-cell>div{display:flex;gap:.5rem;align-items:center}
.hub .actions-cell form{margin:0;display:block}
.hub .actions-cell a,.hub .actions-cell button{display:inline-flex;align-items:center;justify-content:center;height:2.25rem;min-width:5rem;padding:0 .8rem;font-size:.85rem;border-radius:10px;text-decoration:none;font-weight:600}
.hub .actions-cell a{background:var(--soft);color:var(--brand)}
section .row{gap:.75rem;margin-bottom:.75rem}
section>.cards .card{display:flex;flex-direction:column;align-items:flex-start;gap:.6rem}
section>.cards .card h2,section>.cards .card p{margin:0}
.hub .box{min-height:4.5rem;min-width:9rem}
.hub #mission{margin:2rem 0 0;box-shadow:none;background:var(--bg)}
.hub #mission h2{margin-top:0}
.hub .task{display:grid;grid-template-columns:1.25rem 1fr;gap:.75rem;align-items:center;padding:.65rem 0;border-bottom:1px solid var(--line);font-weight:500}
.hub .task input{width:1.1rem;height:1.1rem;margin:0}
@media(max-width:56rem){.hub{grid-template-columns:1fr}.hub aside{position:static;grid-template-columns:repeat(auto-fit,minmax(9rem,1fr))}.hub section{padding:1.25rem}}
~~~~

### FILE: app/static/css/quality.css

~~~~
.actions{display:grid;grid-template-columns:repeat(4,1fr);gap:.75rem;max-width:40rem;margin:0 auto 1.5rem}
.actions>*{display:flex;align-items:center;justify-content:center;height:2.9rem;padding:0;font-size:.95rem;font-weight:600;line-height:1}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:1rem;margin:1.25rem 0}
.kpi{padding:1.1rem 1.25rem;border-radius:18px;color:#fff;background:linear-gradient(135deg,#5146e5,#8b3ff0);box-shadow:0 14px 30px #5146e540;transition:transform .2s}
.kpi:nth-child(2){background:linear-gradient(135deg,#b4307a,#8b3ff0)}.kpi:nth-child(3){background:linear-gradient(135deg,#0f7ab8,#5146e5)}.kpi:nth-child(4){background:linear-gradient(135deg,#0b7f61,#0f7ab8)}
.kpi b{display:block;font-size:2rem;line-height:1.15}.kpi span{font-size:.85rem}
.panel{display:block;background:var(--card);border:1px solid var(--line);border-radius:22px;padding:1.5rem;margin:1.25rem 0;box-shadow:var(--shadow);min-width:0}
.panel h2{margin-top:0}
.axes{display:flex;flex-wrap:wrap;gap:.5rem 1.5rem;font-size:.88rem;background:var(--soft);border-radius:10px;padding:.5rem .8rem}
.chart{width:100%;height:auto;margin-top:.5rem}
.chart .grid{stroke:var(--line)}.chart .axis{stroke:var(--muted)}
.chart text{fill:var(--muted);font:11px sans-serif}.chart .title{fill:var(--ink);font-weight:700;font-size:12px;text-anchor:middle}.chart .value{fill:var(--ink);font-weight:700;text-anchor:middle}
.chart rect{transition:opacity .2s}.chart g:hover rect{opacity:.75}
.legend{display:flex;gap:1.25rem;justify-content:flex-end;font-size:.85rem;margin-top:.75rem}
.legend span::before{content:"";display:inline-block;width:.8rem;height:.8rem;border-radius:3px;background:var(--c);margin-right:.35rem}
.insight{color:var(--ink);font-weight:600;border-left:4px solid var(--brand);padding-left:.75rem}
td.passed{color:#178a55;font-weight:700}td.failed{color:#d93654;font-weight:700}
.row label input{width:6rem;display:inline-block;margin-left:.4rem}
@media(max-width:46rem){.actions,.kpis{grid-template-columns:1fr 1fr}}
@media print{nav,footer,.noexport,canvas{display:none!important}.panel{break-inside:avoid;box-shadow:none}*{print-color-adjust:exact;-webkit-print-color-adjust:exact}}
.tabs{display:flex;flex-wrap:wrap;gap:.5rem;justify-content:center;margin:0 0 1.5rem}
[data-pane][hidden]{display:none}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:1.25rem}
details.suite summary{display:flex;gap:.8rem;align-items:center;cursor:pointer;text-transform:capitalize}
details.suite summary small{margin-left:auto;color:var(--muted);text-transform:none}details.suite summary .badge{padding:.15rem .6rem}
details.suite .row{margin:.75rem 0}
.tags{display:flex;flex-wrap:wrap;gap:.4rem}
.tag{font:600 .78rem "JetBrains Mono",monospace;border-radius:8px;padding:.25rem .6rem;overflow-wrap:anywhere}
.tag.yes{background:#22b57322;color:#178a55}.tag.no{background:#ef4d6722;color:#d93654}
@media(max-width:46rem){.pair{grid-template-columns:1fr}}
@media print{.tabs{display:none}}
~~~~

### FILE: app/static/css/style.css

~~~~
:root{--ink:#161a3a;--muted:#5b6185;--bg:#f4f5fd;--card:#fff;--line:#dfe1f2;--brand:#4b45d6;--soft:#ecebfd}
*{box-sizing:border-box}
body{margin:0;font:16px/1.6 "Segoe UI",system-ui,sans-serif;background:linear-gradient(180deg,#e9e8fc,var(--bg) 22rem) no-repeat var(--bg);color:var(--ink)}
nav{position:sticky;top:0;z-index:5;display:flex;flex-wrap:wrap;gap:.25rem;padding:.75rem 1.5rem;background:var(--ink)}
nav a{color:#fff;text-decoration:none;padding:.4rem .8rem;border-radius:99px}
nav a:hover{background:#ffffff22}
main{max-width:72rem;margin:auto;padding:2.5rem 1.25rem}
a{color:var(--brand)}
h1{font-size:clamp(1.8rem,4vw,2.8rem);line-height:1.15;letter-spacing:-.02em;margin:0 0 .5rem}
h2{font-size:1.2rem}
p{color:var(--muted)}
.hero{padding:1rem 0 2rem;max-width:40rem}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(16rem,1fr));gap:1.25rem;margin:1.5rem 0}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:1.5rem;text-decoration:none;color:var(--ink);box-shadow:0 8px 24px #2b277012}
a.card:hover{border-color:var(--brand)}
form{display:grid;gap:1rem;max-width:22rem}
form.card{max-width:none;align-content:start}
label{font-weight:600}
input,select,textarea{display:block;width:100%;padding:.65rem .8rem;border:1px solid var(--line);border-radius:10px;font:inherit;background:#fff;color:var(--ink)}
:focus-visible{outline:3px solid #9c98f0;outline-offset:2px}
button,.button{display:inline-block;background:var(--brand);color:#fff;border:0;border-radius:10px;padding:.65rem 1.1rem;font:600 1rem inherit;text-decoration:none;cursor:pointer}
button:hover,.button:hover{filter:brightness(1.12)}
button:disabled{opacity:.5;cursor:not-allowed}
code{background:var(--soft);padding:.1rem .35rem;border-radius:5px}
.pill{display:inline-block;background:var(--soft);color:var(--brand);border-radius:99px;padding:.2rem .8rem;font-size:.9rem}
.answer h3{margin:1.25rem 0 .25rem}.answer p{color:var(--ink);margin:.35rem 0}.answer .item{padding-left:1rem}
.code{position:relative}.code pre{overflow:auto;background:var(--ink);color:#eef;padding:2.75rem 1rem 1rem;border-radius:12px}
.code .copy{position:absolute;top:.5rem;right:.5rem;padding:.2rem .7rem;font-size:.85rem}
.error{color:#b3261e}
.scroll{overflow-x:auto;border:1px solid var(--line);border-radius:14px;background:var(--card)}
table{width:100%;border-collapse:collapse;background:var(--card)}
th,td{text-align:left;padding:.75rem;border-bottom:1px solid var(--line)}
tbody tr:hover{background:var(--soft)}
~~~~

### FILE: app/static/js/home.js

~~~~
{
  const $ = id => document.getElementById(id);
  const starter = $('starter'), quiz = $('quiz'), site = location.origin;
  const kits = {
    pw: `from playwright.sync_api import sync_playwright, expect\n\nwith sync_playwright() as p:\n    page = p.chromium.launch(headless=False).new_page()\n    page.goto("${site}/login")\n    page.get_by_test_id("login-username").fill("admin")\n    page.get_by_test_id("login-password").fill("admin123")\n    page.get_by_test_id("login-submit").click()\n    expect(page.get_by_test_id("page-title")).to_have_text("Employees")`,
    se: `from selenium import webdriver\nfrom selenium.webdriver.common.by import By\nfrom selenium.webdriver.support.ui import WebDriverWait\n\ndriver = webdriver.Chrome()\ndriver.get("${site}/login")\nfor test_id, value in [("login-username", "admin"), ("login-password", "admin123")]:\n    driver.find_element(By.CSS_SELECTOR, f"[data-testid={test_id}]").send_keys(value)\ndriver.find_element(By.CSS_SELECTOR, "[data-testid=login-submit]").click()\nWebDriverWait(driver, 10).until(lambda d: "Employees" in d.page_source)\ndriver.quit()`,
    java: `WebDriver driver = new ChromeDriver();\ndriver.get("${site}/login");\ndriver.findElement(By.cssSelector("[data-testid=login-username]")).sendKeys("admin");\ndriver.findElement(By.cssSelector("[data-testid=login-password]")).sendKeys("admin123");\ndriver.findElement(By.cssSelector("[data-testid=login-submit]")).click();\nnew WebDriverWait(driver, Duration.ofSeconds(10))\n    .until(ExpectedConditions.urlContains("/automation"));\ndriver.quit();`,
    pm: `GET ${site}/api/lab/employees\n\n// Scripts > Post-response\npm.test("Status is 200", () => pm.response.to.have.status(200));\npm.test("Has data", () => pm.expect(pm.response.json().data).to.be.an("array"));`
  };
  const pick = key => {
    starter.querySelector('pre').textContent = kits[key];
    starter.querySelectorAll('[data-kit]').forEach(b => b.setAttribute('aria-pressed', b.dataset.kit === key));
  };
  starter.addEventListener('click', e => {
    if (e.target.dataset.kit) pick(e.target.dataset.kit);
    if (e.target.classList.contains('copy')) navigator.clipboard.writeText(starter.querySelector('pre').textContent).then(() => e.target.textContent = 'Copied');
  });
  pick('pw');

  const questions = [ // [question, options, correct index, reason]
    ['Which status code means a record was created?', ['200', '201', '204'], 1, '201 Created.'],
    ['What is the best way to wait for a button?', ['A fixed sleep', 'An expectation that waits', 'Reload until it shows'], 1, 'It waits only as long as needed.'],
    ['Which request changes only one field?', ['PUT', 'PATCH', 'GET'], 1, 'PATCH sends just what changes.'],
    ['What does a page object hold?', ['Screen actions', 'Test results', 'Passwords'], 0, 'Actions live there, checks stay in tests.'],
    ['No token is sent to a protected API. Expect?', ['404', '500', '401'], 2, '401 Unauthorized.']];
  let n = 0, score = 0;
  const ask = () => {
    const [text, options] = questions[n];
    $('q-count').textContent = `Question ${n + 1} of ${questions.length}`;
    $('q-text').textContent = text;
    $('q-note').textContent = '';
    $('q-next').hidden = true;
    $('q-options').replaceChildren(...options.map((o, i) => Object.assign(document.createElement('button'), { type: 'button', textContent: o, onclick: () => answer(i) })));
  };
  const answer = i => {
    const [, , right, why] = questions[n];
    if (i === right) score++;
    [...$('q-options').children].forEach((b, k) => { b.disabled = true; if (k === right) b.setAttribute('aria-pressed', 'true'); });
    $('q-note').textContent = `${i === right ? 'Correct.' : 'Not quite.'} ${why}`;
    $('q-next').hidden = false;
    $('q-next').textContent = n === questions.length - 1 ? 'See score' : 'Next';
  };
  $('q-next').onclick = () => {
    if (++n < questions.length) return ask();
    if (n > questions.length) { n = score = 0; return ask(); }
    $('q-text').textContent = `You scored ${score} of ${questions.length}`;
    $('q-count').textContent = $('q-note').textContent = '';
    $('q-options').replaceChildren();
    $('q-next').textContent = 'Try again';
  };
  ask();

  fetch('/quality/data').then(r => r.json()).then(d => {
    const tests = suite => d.catalog.filter(s => s.suite === suite).reduce((n, s) => n + s.tests.length, 0);
    const values = { employees: Object.values(d.live.departments).reduce((a, b) => a + b, 0), ui: tests('ui'), api: tests('api'), routes: d.coverage.api.length };
    document.querySelectorAll('[data-stat]').forEach(el => el.textContent = values[el.dataset.stat]);
  }).catch(() => {});
}
~~~~

### FILE: app/static/js/hub.js

~~~~
{
const $ = id => document.getElementById(id);
const on = (id, event, fn) => $(id)?.addEventListener(event, fn);
const say = text => $('result').textContent = text;

on('sort', 'click', () => {
  const body = $('people').tBodies[0];
  body.dataset.dir = body.dataset.dir === '1' ? '-1' : '1';
  [...body.rows].sort((a, b) => body.dataset.dir * a.cells[0].textContent.localeCompare(b.cells[0].textContent))
    .forEach(row => body.append(row));
});
on('demo', 'submit', e => {
  e.preventDefault();
  const data = {};
  new FormData(e.target).forEach((v, k) => (data[k] ||= []).push(v.name ?? v));
  $('out').textContent = JSON.stringify(data, null, 2);
});
on('demo', 'reset', () => $('out').textContent = '');

on('single', 'click', () => say('Clicked'));
on('double', 'dblclick', () => say('Double clicked'));
on('context', 'contextmenu', e => { e.preventDefault(); say('Right clicked'); });
on('alert', 'click', () => { alert('Hello from alert'); say('Alert closed'); });
on('confirm', 'click', () => say(confirm('Continue?') ? 'Accepted' : 'Dismissed'));
on('prompt', 'click', () => say('Prompt value: ' + prompt('Your name?')));
on('delay', 'click', () => setTimeout(() => $('later').innerHTML = '<button data-testid="delayed">I appeared</button>', 3000));
on('enable', 'click', () => setTimeout(() => { $('target').disabled = false; $('target').textContent = 'Enabled button'; }, 3000));
on('target', 'click', () => say('Enabled button clicked'));
on('toast', 'click', () => {
  const t = document.createElement('div');
  t.className = 'toast'; t.dataset.testid = 'toast'; t.textContent = 'Saved successfully';
  document.body.append(t); setTimeout(() => t.remove(), 3000);
});
on('window', 'click', () => window.open('/', '_blank', 'width=500,height=500'));

on('open', 'click', () => $('modal').showModal());
on('close', 'click', () => $('modal').close());
document.querySelectorAll('[data-tab]').forEach(b => b.onclick = () => $('panel').textContent = b.dataset.tab);
on('drag', 'dragstart', e => e.dataTransfer.setData('text', 'item'));
on('drop', 'dragover', e => e.preventDefault());
on('drop', 'drop', e => { e.preventDefault(); $('drop').textContent = 'Dropped!'; });
on('add', 'click', () => $('list').insertAdjacentHTML('beforeend', `<li>Item ${$('list').children.length + 1}</li>`));
on('remove', 'click', () => $('list').lastElementChild?.remove());
on('load', 'click', () => { $('loaded').textContent = 'Loading...'; setTimeout(() => $('loaded').textContent = 'Data loaded', 3000); });
if ($('shadow')) $('shadow').attachShadow({ mode: 'open' }).innerHTML = '<input data-testid="shadow-input" placeholder="Inside shadow DOM">';

// Deliberate defects for the Bugs section. Do not fix.
on('b-count', 'click', () => $('b-num').textContent = +$('b-num').textContent + 2);
on('b-send', 'click', () => $('b-msg').textContent = $('b-mail').value ? 'Subscribed' : 'Enter an email');
on('b-all', 'change', e => [...document.querySelectorAll('.b-item')].slice(0, -1).forEach(b => b.checked = e.target.checked));
on('b-sort', 'click', () => [...$('b-list').children].sort((a, b) => a.textContent.localeCompare(b.textContent)).forEach(li => $('b-list').append(li)));
on('b-save', 'click', () => $('b-saved').textContent = 'Error: not saved');

}
~~~~

### FILE: app/static/js/mission.js

~~~~
{
  const box = document.getElementById('mission');
  const key = `tasks-${box.dataset.section}`;
  const boxes = [...box.querySelectorAll('[data-task]')];
  let done = [];
  try { done = JSON.parse(localStorage.getItem(key)) || []; } catch {}
  const update = () => {
    const count = boxes.filter(b => b.checked).length;
    box.querySelector('.progress i').style.width = `${count / boxes.length * 100}%`;
    box.querySelector('.progress + p').textContent = count === boxes.length ? 'All tasks done for this screen.' : `${count} of ${boxes.length} done`;
    try { localStorage.setItem(key, JSON.stringify(boxes.filter(b => b.checked).map(b => b.dataset.task))); } catch {}
  };
  boxes.forEach(b => { b.checked = done.includes(b.dataset.task); b.onchange = update; });
  update();
}
~~~~

### FILE: app/static/js/motion.js

~~~~
// Scroll reveal and hover tilt. Switched off for automated browsers and reduced motion.
function motion() {
if (!navigator.webdriver && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const seen = new IntersectionObserver(list => list.forEach(e => e.isIntersecting && e.target.classList.add('in')), { threshold: .12 });
  document.querySelectorAll('.story').forEach(s => { s.classList.add('wait'); seen.observe(s); });
  const tilt = (area, target, degrees) => {
    area.addEventListener('pointermove', e => {
      const r = area.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
      target.style.transform = `perspective(900px) rotateY(${x * degrees}deg) rotateX(${-y * degrees}deg)`;
    });
    area.addEventListener('pointerleave', () => target.style.transform = '');
  };
  document.querySelectorAll('.scene').forEach(s => tilt(s, s.firstElementChild, 24));
  if (!location.pathname.startsWith('/api-testing') && !location.pathname.startsWith('/automation'))
    // never tilt a box someone has to click or type inside
    document.querySelectorAll('div.card:not(.answer), a.card, .kpi').forEach(c => { if (!c.querySelector('button, input, select, textarea')) tilt(c, c, 8); });
}
}
motion();
addEventListener('page:load', motion);
~~~~

### FILE: app/static/js/playground.js

~~~~
{
  const $ = id => document.getElementById(id);
  $('play').addEventListener('click', async e => {
    const chip = e.target.closest('.chip');
    if (chip) {
      $('p-method').value = chip.dataset.m;
      $('p-path').value = chip.dataset.path;
      $('p-body').value = chip.dataset.body;
      return;
    }
    if (e.target.id !== 'p-send') return;
    const method = $('p-method').value, path = $('p-path').value.trim();
    if (!path.startsWith('/api/lab/')) return $('p-status').textContent = 'The path must start with /api/lab/';
    const headers = {};
    if ($('p-auth').checked) headers['X-API-Key'] = 'lab-key-123';
    const body = method === 'GET' || method === 'DELETE' ? undefined : $('p-body').value;
    if (body !== undefined) headers['Content-Type'] = 'application/json';
    const start = performance.now();
    try {
      const res = await fetch(path, { method, headers, body });
      const text = await res.text();
      $('p-status').textContent = `${res.status} ${res.statusText} · ${Math.round(performance.now() - start)} ms`;
      try { $('p-response').textContent = text ? JSON.stringify(JSON.parse(text), null, 2) : '(empty body)'; }
      catch { $('p-response').textContent = text; }
      $('p-assert').textContent = `pm.test("Status is ${res.status}", () => pm.response.to.have.status(${res.status}));\npm.test("Fast enough", () => pm.expect(pm.response.responseTime).to.be.below(1000));`;
    } catch {
      $('p-status').textContent = 'The request did not reach the server.';
    }
  });
}
~~~~

### FILE: app/static/js/quality.js

~~~~
{
const $ = id => document.getElementById(id);
const GOOD = '#22b573', BAD = '#ef4d67';
let csrf = '', last = '';
const safe = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const tile = (value, label) => `<div class="kpi"><b>${value}</b><span>${label}</span></div>`;
const empty = '<p>No data yet.</p>';

const nice = max => { const step = Math.pow(10, Math.floor(Math.log10(max || 1))); return Math.max(4, Math.ceil(max / step) * step); };
function frame(max, xTitle, yTitle, body) {
  let grid = '';
  for (let i = 0; i <= 4; i++) {
    const y = 250 - i * 57.5;
    grid += `<line class="grid" x1="60" x2="630" y1="${y}" y2="${y}"/><text class="tick" x="52" y="${y + 4}" text-anchor="end">${+(max * i / 4).toFixed(1)}</text>`;
  }
  return `<svg viewBox="0 0 640 310" class="chart" role="img" aria-label="${yTitle} by ${xTitle}">${grid}<line class="axis" x1="60" x2="60" y1="20" y2="250"/><line class="axis" x1="60" x2="630" y1="250" y2="250"/>${body}<text class="title" x="345" y="302">${xTitle}</text><text class="title" transform="translate(14 135) rotate(-90)">${yTitle}</text></svg>`;
}
function bars(items, xTitle, yTitle) { // items: [{label, tip, parts: [[value, color]]}]
  if (!items.length) return empty;
  const max = nice(Math.max(...items.map(i => i.parts.reduce((s, p) => s + p[0], 0)))), w = 570 / items.length, bw = Math.min(w * .65, 60);
  return frame(max, xTitle, yTitle, items.map((item, i) => {
    const x = 60 + i * w + (w - bw) / 2;
    let y = 250, out = `<g><title>${safe(item.tip)}</title>`;
    item.parts.forEach(([v, color]) => {
      const h = v / max * 230; y -= h;
      out += `<rect x="${x}" y="${y}" width="${bw}" height="${h}" rx="3" fill="${color}"/>`;
    });
    if (items.length <= 12) out += `<text class="value" x="${x + bw / 2}" y="${y - 5}">${+item.parts.reduce((s, p) => s + p[0], 0).toFixed(1)}</text>`;
    if (items.length <= 10 || i % Math.ceil(items.length / 10) === 0) out += `<text class="tick" x="${x + bw / 2}" y="268" text-anchor="middle">${safe(item.label)}</text>`;
    return out + '</g>';
  }).join(''));
}
const legend = '<div class="legend"><span style="--c:#22b573">Passed</span><span style="--c:#ef4d67">Failed</span></div>';
const stack = (label, p, f, extra = '') => ({ label, parts: [[p, GOOD], [f, BAD]], tip: `${extra || label}: ${p} passed, ${f} failed` });
function line(points, median, p95) {
  if (points.length < 2) return empty;
  const max = nice(Math.max(...points.map(p => p.ms))), X = i => 60 + i / (points.length - 1) * 570, Y = v => 250 - v / max * 230;
  const ticks = [0, .25, .5, .75, 1].map(q => { const i = Math.round(q * (points.length - 1)); return `<text class="tick" x="${X(i)}" y="268" text-anchor="middle">${i + 1}</text>`; }).join('');
  const ref = (v, color, name) => `<line x1="60" x2="630" y1="${Y(v)}" y2="${Y(v)}" stroke="${color}" stroke-dasharray="6 4"/><text class="value" x="590" y="${Y(v) - 5}">${name}</text>`;
  const dots = points.map((p, i) => `<circle cx="${X(i)}" cy="${Y(p.ms)}" r="3" fill="${p.ok ? '#7c72ff' : BAD}"><title>Request ${i + 1}: ${p.ms} ms</title></circle>`).join('');
  return frame(max, 'Request number', 'Milliseconds', `<polyline points="${points.map((p, i) => `${X(i)},${Y(p.ms)}`).join(' ')}" fill="none" stroke="#7c72ff" stroke-width="1.5"/>${dots}${ref(median, GOOD, 'median')}${ref(p95, '#f59e0b', 'p95')}${ticks}`);
}
const area = f => f.replace('test_', '').replace('_', ' ');
const note = (id, text) => $(`${id}-note`).textContent = text;

function render(d) {
  $('source').textContent = d.running ? `Running ${d.running} tests…` : d.source;
  const latest = {};
  d.history.filter(r => r.suite !== 'ui').forEach(r => latest[r.section] = r);
  const sum = key => Object.values(latest).reduce((s, r) => s + r[key], 0);
  const groups = {};
  d.ui.forEach(r => { const g = groups[area(r.file)] ||= [0, 0]; g[r.status === 'passed' ? 0 : 1]++; });
  const uiFail = d.ui.filter(r => r.status !== 'passed'), real = uiFail.filter(r => !r.planted && !r.file.includes('planted')).length;
  $('kpis').innerHTML = tile(d.ui.length, 'UI tests in the latest run') + tile(uiFail.length, 'UI failures') + tile(sum('passed') + sum('failed'), 'API tests, latest runs') + tile(sum('failed'), 'API failures');
  $('ui').innerHTML = legend + bars(Object.entries(groups).map(([k, [p, f]]) => stack(k, p, f)), 'Test area', 'Tests');
  note('ui', d.ui.length ? `Right now: ${uiFail.length} of ${d.ui.length} failed. ${real} of those are outside the planted bugs.` : '');
  $('api').innerHTML = legend + bars(Object.entries(latest).map(([k, r]) => stack(area(k), r.passed, r.failed)), 'API section', 'Tests');
  note('api', Object.keys(latest).length ? `Right now: ${sum('passed')} passed and ${sum('failed')} failed across ${Object.keys(latest).length} sections.` : 'Press Run all API tests on the Run tests tab.');
  $('history').innerHTML = legend + bars(d.history.map((r, i) => stack(`#${i + 1}`, r.passed, r.failed, `Run ${i + 1}, ${r.suite || 'api'} ${r.section}, ${r.at}`)), 'Run number', 'Tests');
  note('history', d.history.length ? 'Each bar is one section run. Hover a bar to see its section and time.' : '');

  const points = d.load.points, ms = points.map(p => p.ms).sort((a, b) => a - b);
  const at = q => ms.length ? ms[Math.min(ms.length - 1, Math.floor(ms.length * q))] : 0;
  const rps = d.load.seconds ? Math.round(points.length / d.load.seconds) : 0, errors = points.filter(p => !p.ok).length;
  $('load-kpis').innerHTML = tile(`${at(.5)} ms`, 'median') + tile(`${at(.95)} ms`, '95th percentile') + tile(rps, 'requests per second') + tile(errors, 'errors');
  $('line').innerHTML = line(points, at(.5), at(.95));
  note('line', ms.length ? `Right now: half answered within ${at(.5)} ms, 95% within ${at(.95)} ms, with ${errors} errors.` : 'Start a load test to fill this.');
  const max = ms.at(-1) || 0, buckets = Array(8).fill(0);
  ms.forEach(v => buckets[Math.min(7, Math.floor(v / (max || 1) * 8))]++);
  $('spread').innerHTML = ms.length ? bars(buckets.map((n, i) => ({ label: `${Math.round(max * i / 8)}–${Math.round(max * (i + 1) / 8)}`, parts: [[n, '#8b3ff0']], tip: `${n} requests` })), 'Response time (ms)', 'Requests') : empty;
  note('spread', ms.length ? `Right now: ${buckets[0]} of ${ms.length} requests fell in the fastest range.` : '');
  $('runs').innerHTML = bars(d.load_runs.map((r, i) => ({ label: `#${i + 1} (${r.users}u)`, parts: [[r.p95, '#0f8fd6']], tip: `${r.at}: ${r.users} users, ${r.requests} requests` })), 'Run (users)', 'p95 ms');
  note('runs', d.load_runs.length > 1 ? `Latest p95 is ${d.load_runs.at(-1).p95} ms, the run before was ${d.load_runs.at(-2).p95} ms. Small local tests vary, so compare several.` : 'Run two or more load tests to compare.');
  $('runs-table').innerHTML = d.load_runs.length ? '<table><tr><th>Run</th><th>When</th><th>Users</th><th>Requests</th><th>Median ms</th><th>p95 ms</th><th>Per second</th><th>Errors</th></tr>' + d.load_runs.map((r, i) => `<tr><td>#${i + 1}</td><td>${safe(r.at)}</td><td>${r.users}</td><td>${r.requests}</td><td>${r.p50}</td><td>${r.p95}</td><td>${r.rps}</td><td>${r.errors}</td></tr>`).join('') + '</table>' : '';
  const slow = [...d.ui].sort((a, b) => b.time - a.time).slice(0, 8);
  $('slow').innerHTML = bars(slow.map((r, i) => ({ label: `${i + 1}`, parts: [[r.time, '#d6459b']], tip: r.name })), 'Rank', 'Seconds');
  $('slow-names').innerHTML = slow.map(r => `<li><code>${safe(r.name)}</code> ${r.time} s</li>`).join('');
  note('slow', slow.length ? `Right now: the slowest is ${slow[0].name} at ${slow[0].time} s.` : '');
  const count = (obj, color) => Object.entries(obj).map(([k, v]) => ({ label: k, tip: `${k}: ${v}`, parts: [[v, color]] }));
  $('live-dept').innerHTML = bars(count(d.live.departments, '#5146e5'), 'Department', 'Records');
  $('live-leave').innerHTML = bars(count(d.live.leave, '#0f8fd6'), 'Status', 'Records');
  renderTests(d);
  renderCoverage(d.coverage);
  if (d.load.running) $('load-note').textContent = `Running: ${points.length} of ${d.load.total}`;
  else if ($('load-note').textContent.startsWith('Running') || $('load-note').textContent === 'Starting…') $('load-note').textContent = 'Finished.';
  if ($('start')) $('start').disabled = d.load.running;
}

let data, filter = '';
const open = new Set();
function renderTests(d) {
  data = d;
  const word = $('find').value.toLowerCase(), busy = !!d.running || !d.csrf;
  $('run-state').textContent = d.running ? `Running ${d.running}…` : d.error || 'Ready';
  document.querySelectorAll('[data-run]').forEach(b => b.disabled = busy);
  $('studio').innerHTML = d.catalog.filter(s => !filter || s.suite === filter).map(s => {
    const done = d.results[s.id];
    const saved = s.suite === 'ui' ? d.ui.filter(r => r.file === `test_${s.name}`) : [];
    const rows = done ? done.rows : saved;
    const tests = s.tests.filter(t => `${t.title} ${s.name}`.toLowerCase().includes(word));
    if (!tests.length) return '';
    const failed = rows.filter(r => r.status !== 'passed').length;
    const lines = tests.map(t => {
      const hits = rows.filter(r => r.name.split('[')[0] === t.name);
      const status = !hits.length ? 'pending' : hits.every(r => r.status === 'passed') ? 'passed' : 'failed';
      const time = hits.length ? `${hits.reduce((n, r) => n + r.time, 0).toFixed(2)} s` : '–';
      const message = hits.find(r => r.message)?.message;
      return `<div class="case"><span class="badge ${status}">${status}</span><span>${safe(t.title)}</span><small>${time}</small>${message ? `<code>${safe(message)}</code>` : ''}</div>`;
    }).join('');
    return `<details class="suite" data-id="${s.id}" ${open.has(s.id) || word ? 'open' : ''}><summary><span class="badge">${s.suite.toUpperCase()}</span><b>${safe(s.name.replace('_', ' '))}</b><small>${rows.length ? `${rows.length - failed} passed, ${failed} failed` : `${s.tests.length} tests, not run`}</small></summary>
      <div class="row"><button data-run="${s.id}" data-testid="run-${s.suite}-${s.name}" ${busy ? 'disabled' : ''}>▶ Run this file</button>${done ? `<a target="_blank" href="/quality/tests/report/${s.suite}/${s.name}">HTML report</a>` : ''}</div>${lines}</details>`;
  }).join('') || '<p>No test matches.</p>';
  $('studio').querySelectorAll('details').forEach(e => e.ontoggle = () => e.open ? open.add(e.dataset.id) : open.delete(e.dataset.id));
}
function renderCoverage(c) {
  const block = (title, items) => {
    const done = items.filter(i => i.covered).length, pct = items.length ? Math.round(done / items.length * 100) : 0;
    return `<div class="panel"><h2>${safe(title)}</h2><div class="progress"><i style="width:${pct}%"></i></div><p>${done} of ${items.length} covered (${pct}%)</p><div class="tags">${items.map(i => `<span class="tag ${i.covered ? 'yes' : 'no'}">${i.covered ? '✓' : '✕'} ${safe(i.name)}</span>`).join('')}</div></div>`;
  };
  $('cover').innerHTML = c.ui.map(s => block(`UI screen: ${s.name}`, s.items)).join('') + block('API routes', c.api);
}
function show(view) {
  document.querySelectorAll('[data-pane]').forEach(p => p.hidden = p.dataset.pane !== view);
  document.querySelectorAll('[data-view]').forEach(b => b.setAttribute('aria-pressed', b.dataset.view === view));
  try { sessionStorage.setItem('qview', view); } catch {}
}
$('dash').addEventListener('click', async e => {
  const t = e.target.closest('button');
  if (!t) return;
  if (t.dataset.view) return show(t.dataset.view);
  if ('filter' in t.dataset) { filter = t.dataset.filter; return renderTests(data); }
  if (!t.dataset.run) return;
  document.querySelectorAll('[data-run]').forEach(b => b.disabled = true);
  $('run-state').textContent = 'Starting…';
  const res = await fetch(`/quality/tests/run/${t.dataset.run}`, { method: 'POST', headers: { 'X-CSRF': csrf } });
  if (!res.ok) $('run-state').textContent = (await res.json()).detail;
});
$('find').addEventListener('input', () => data && renderTests(data));
let first = 'how';
try { first = sessionStorage.getItem('qview') || 'how'; } catch {}
show(first);

const root = $('dash');
async function refresh() {
  if (!root.isConnected) return; // left the dashboard
  try {
    const d = await (await fetch('/quality/data')).json();
    if (!root.isConnected) return;
    csrf = d.csrf;
    const now = JSON.stringify([d.history, d.load, d.load_runs, d.ui, d.running, d.results, d.error, d.catalog, d.live, d.coverage]);
    if (now !== last) { last = now; render(d); }
    setTimeout(refresh, d.load.running ? 400 : 2500);
  } catch { setTimeout(refresh, 5000); }
}
$('start')?.addEventListener('click', async () => {
  const res = await fetch('/quality/load', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-CSRF': csrf }, body: JSON.stringify({ users: +$('users').value, requests: +$('total').value }) });
  const body = await res.json();
  $('load-note').textContent = res.ok ? 'Starting…' : (typeof body.detail === 'string' ? body.detail : 'Users 1 to 20, requests 10 to 200.');
});
$('dl-html').addEventListener('click', async () => {
  const css = (await Promise.all(['app', 'quality'].map(n => fetch(`/static/css/${n}.css`).then(r => r.text())))).join('\n');
  const copy = $('dash').cloneNode(true);
  copy.querySelectorAll('.noexport').forEach(n => n.remove());
  const page = `<!doctype html><meta charset="utf-8"><title>Quality report</title><style>${css}</style><main><div id="dash">${copy.innerHTML}</div><p>Generated ${new Date().toLocaleString()}</p></main>`;
  const link = document.createElement('a');
  link.href = URL.createObjectURL(new Blob([page], { type: 'text/html' }));
  link.download = 'quality-report.html';
  link.click();
  URL.revokeObjectURL(link.href);
});
refresh();

}
~~~~

### FILE: app/static/js/router.js

~~~~
// Moves between pages without reloading: fetch the next page and swap its content.
{
  const main = document.querySelector('main');
  const loaded = new Set([...document.scripts].map(s => s.src).filter(src => src && !src.startsWith(location.origin)));
  const skip = ['/static', '/docs', '/redoc', '/framework/report', '/api-testing/report', '/quality/report'];
  let turn = 0;

  async function runScripts() {
    for (const old of main.querySelectorAll('script')) {
      if (loaded.has(old.src)) continue;
      const script = document.createElement('script');
      await new Promise(done => {
        if (old.src) {
          script.src = old.src;
          script.onload = () => { if (!old.src.startsWith(location.origin)) loaded.add(old.src); done(); };
          script.onerror = done;
          old.replaceWith(script);
        } else {
          script.textContent = old.textContent;
          old.replaceWith(script);
          done();
        }
      });
    }
  }

  async function visit(url, options = {}, push = true) {
    const mine = ++turn, from = location.pathname;
    document.body.classList.add('loading');
    try {
      const response = await fetch(url, options);
      if (!(response.headers.get('content-type') || '').includes('text/html')) return location.assign(url);
      const next = new DOMParser().parseFromString(await response.text(), 'text/html');
      if (mine !== turn) return;
      const target = new URL(response.url);
      target.hash = new URL(url, location.href).hash;
      if (push) history[target.pathname === from ? 'replaceState' : 'pushState']({}, '', target);
      document.querySelectorAll('nav > a').forEach(a => a.remove());
      const theme = document.querySelector('nav .theme');
      next.querySelectorAll('nav > a').forEach(a => theme.before(a));
      document.querySelector('footer').innerHTML = next.querySelector('footer').innerHTML;
      document.title = next.title;
      main.style.visibility = 'hidden'; // until the page's own scripts are ready
      main.innerHTML = next.querySelector('main').innerHTML;
      await runScripts();
      main.style.visibility = '';
      const stay = target.pathname === from || (from.startsWith('/automation') && target.pathname.startsWith('/automation'));
      if (target.hash) document.querySelector(target.hash)?.scrollIntoView();
      else if (!stay) scrollTo(0, 0);
      dispatchEvent(new Event('page:load'));
    } catch {
      location.assign(url);
    } finally {
      main.style.visibility = '';
      document.body.classList.remove('loading');
    }
  }

  const internal = url => url.origin === location.origin && !skip.some(p => url.pathname.startsWith(p));

  document.addEventListener('click', e => {
    const link = e.target.closest('a[href]');
    if (!link || e.defaultPrevented || e.button || e.ctrlKey || e.metaKey || e.shiftKey || link.target || link.hasAttribute('download')) return;
    const url = new URL(link.href);
    if (!internal(url) || link.getAttribute('href').startsWith('#')) return;
    e.preventDefault();
    visit(url.href);
  });

  document.addEventListener('submit', e => {
    if (e.defaultPrevented) return; // cancelled confirm, or handled by the page
    const form = e.target, url = new URL(form.getAttribute('action') || location.href, location.href);
    if (!internal(url) || form.method === 'dialog') return;
    e.preventDefault();
    const data = new URLSearchParams(new FormData(form));
    if (form.method === 'post') visit(url.href, { method: 'POST', body: data });
    else { url.search = data; visit(url.href); }
  });

  addEventListener('popstate', () => visit(location.href, {}, false));
}
~~~~

### FILE: app/static/js/themes.js

~~~~
(() => {
  const picker = document.getElementById('theme-menu');
  const toggle = document.getElementById('theme-toggle');
  const canvas = document.getElementById('season');
  const hint = document.getElementById('season-hint');
  const c = canvas.getContext('2d');
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const CELL = 6;
  let W, H, theme, choice, bits = [], pile = [], balls = [], spray = [], held = null, last = null, t = 0;

  const read = () => { try { return localStorage.getItem('season'); } catch { return null; } };
  const auto = () => {
    if (navigator.webdriver) return 'off'; // keeps automated test runs clean
    const m = new Date().getMonth();
    return m === 11 ? 'christmas' : m < 2 ? 'winter' : m >= 3 && m <= 5 ? 'summer' : 'off';
  };
  const rand = (a, b) => a + Math.random() * (b - a);
  const make = anywhere => ({ x: rand(0, W), y: anywhere ? rand(0, H) : -20, r: rand(1.5, 3), s: rand(.4, 1), a: rand(0, 6) });

  // Home page only: hides after 6 seconds; closing it silences it until the tab is closed.
  let timer;
  function showHint() {
    if (!hint) return;
    let closed;
    try { closed = sessionStorage.getItem('snowHint'); } catch {}
    hint.hidden = theme !== 'christmas' || location.pathname !== '/' || !!closed;
    clearTimeout(timer);
    if (!hint.hidden) timer = setTimeout(() => hint.hidden = true, 6000);
  }
  document.getElementById('hint-close')?.addEventListener('click', () => {
    try { sessionStorage.setItem('snowHint', '1'); } catch {}
    hint.hidden = true;
  });

  addEventListener('page:load', showHint);

  function start() {
    theme = choice === 'auto' ? auto() : choice;
    fit();
    const count = { christmas: 30, winter: 28, summer: 14 }[theme] || 0;
    bits = Array.from({ length: Math.round(Math.min(count, W / 10)) }, () => make(true));
    pile = new Array(Math.ceil(W / CELL) + 1).fill(0);
    balls = []; spray = []; held = null;
    showHint();
  }

  function fit() {
    W = canvas.width = innerWidth; H = canvas.height = innerHeight;
  }

  function resize() {
    fit();
    const columns = Math.ceil(W / CELL) + 1;
    pile = Array.from({ length: columns }, (_, i) => pile[Math.floor(i / columns * pile.length)] || 0);
    bits.forEach(p => p.x %= W);
    balls.forEach(b => { b.x = Math.min(b.x, W - b.r); b.y = Math.min(b.y, H - b.r); });
  }

  // ---- snow physics ----
  const index = x => Math.max(0, Math.min(pile.length - 1, Math.round(x / CELL)));
  const floor = x => H - pile[index(x)];
  const add = (x, amount) => { const i = index(x); pile[i] = Math.min(22, pile[i] + amount); };

  function settle() { // steep piles slide until they reach a natural slope
    for (let i = 0; i < pile.length - 1; i++) {
      const d = pile[i] - pile[i + 1];
      if (Math.abs(d) > 4) { const move = (Math.abs(d) - 4) * .25 * Math.sign(d); pile[i] -= move; pile[i + 1] += move; }
    }
  }

  function kick(x, y, vx, vy, amount) {
    for (let n = 0; n < amount && spray.length < 300; n++)
      spray.push({ x, y, vx: vx * rand(.2, .7) + rand(-2, 2), vy: vy * rand(.1, .4) - rand(1, 5), r: rand(1.5, 3.5) });
  }

  function physics() {
    settle();
    pile = pile.map(h => h < .3 ? h * .99 : h * .9998); // melts: half gone in about a minute
    balls.forEach(b => { if (b !== held) b.r *= .99985; });
    balls = balls.filter(b => b === held || b.r > 6);
    spray = spray.filter(p => {
      p.vy += .3; p.x += p.vx; p.y += p.vy; p.vx *= .99;
      if (p.y < floor(p.x)) return p.x > 0 && p.x < W;
      add(p.x, p.r * .35);
      return false;
    });
    for (const b of balls) {
      if (b === held) continue;
      b.vy += .45; b.x += b.vx; b.y += b.vy;
      if (b.x < b.r || b.x > W - b.r) { b.x = Math.max(b.r, Math.min(W - b.r, b.x)); b.vx *= -.7; }
      const ground = floor(b.x);
      if (b.y + b.r >= ground) {
        if (b.vy > 7) kick(b.x, ground - 4, b.vx, -b.vy, 14);
        b.y = ground - b.r; b.vy = Math.abs(b.vy) > 2 ? -b.vy * .35 : 0;
        b.vx = b.vx * .985 + (pile[index(b.x - 18)] - pile[index(b.x + 18)]) * .012; // roll downhill
        const i = index(b.x), take = Math.min(pile[i], Math.abs(b.vx) * .5);
        pile[i] -= take; b.r = Math.min(55, Math.sqrt(b.r * b.r + take * 2.5)); // grow while rolling
      }
      b.spin += b.vx / b.r;
    }
    for (let i = 0; i < balls.length; i++) for (let j = i + 1; j < balls.length; j++) {
      const a = balls[i], b = balls[j], dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy) || 1, gap = a.r + b.r - d;
      if (gap <= 0) continue;
      const nx = dx / d, ny = dy / d, ma = a.r * a.r, mb = b.r * b.r, share = mb / (ma + mb);
      a.x -= nx * gap * share; a.y -= ny * gap * share; b.x += nx * gap * (1 - share); b.y += ny * gap * (1 - share);
      const closing = (b.vx - a.vx) * nx + (b.vy - a.vy) * ny;
      if (closing < 0) {
        const push = -1.5 * closing / (1 / ma + 1 / mb);
        a.vx -= push * nx / ma; a.vy -= push * ny / ma; b.vx += push * nx / mb; b.vy += push * ny / mb;
      }
    }
  }

  function snowball(b) {
    c.save(); c.translate(b.x, b.y);
    const shade = c.createRadialGradient(-b.r * .35, -b.r * .35, 1, 0, 0, b.r);
    shade.addColorStop(0, '#fff'); shade.addColorStop(1, '#c4d8f2');
    circle(0, 0, b.r, shade, '#8fb0d8');
    c.rotate(b.spin);
    for (const [x, y] of [[.5, .1], [-.3, .45], [-.15, -.55]]) circle(x * b.r, y * b.r, b.r * .08, '#b4cbea');
    c.restore();
  }

  function circle(x, y, r, fill, line) {
    c.beginPath(); c.arc(x, y, r, 0, 7); c.fillStyle = fill; c.fill();
    if (line) { c.strokeStyle = line; c.stroke(); }
  }

  // Six-armed stellar dendrite, the shape of a real star snow crystal.
  function crystal(p) {
    const R = p.r * 3.5;
    c.save(); c.translate(p.x, p.y); c.rotate(p.a);
    c.strokeStyle = 'rgba(70,160,220,.65)'; c.lineWidth = 1;
    for (let arm = 0; arm < 6; arm++) {
      c.rotate(Math.PI / 3);
      c.beginPath(); c.moveTo(0, 0); c.lineTo(0, -R);
      for (const at of [.45, .72]) {
        const side = R * (1 - at) * .7;
        c.moveTo(-side, -R * at - side); c.lineTo(0, -R * at); c.lineTo(side, -R * at - side);
      }
      c.stroke();
    }
    c.restore();
  }

  function summer() {
    const x = W, y = (document.querySelector('nav')?.offsetHeight || 60) + 40;
    const glow = c.createRadialGradient(x, y, 20, x, y, 220);
    glow.addColorStop(0, 'rgba(255,183,3,.18)'); glow.addColorStop(1, 'rgba(255,140,0,0)');
    c.fillStyle = glow; c.fillRect(x - 220, y - 220, 220, 440);
    c.strokeStyle = 'rgba(255,183,3,.8)'; c.lineWidth = 3;
    for (let i = 0; i < 14; i++) {
      const a = i * Math.PI / 7 + (still ? 0 : t / 300);
      c.beginPath(); c.moveTo(x + Math.cos(a) * 42, y + Math.sin(a) * 42); c.lineTo(x + Math.cos(a) * 56, y + Math.sin(a) * 56); c.stroke();
    }
    c.lineWidth = 1; circle(x, y, 34, '#ffc83d'); // centred on the edge, so half is visible
  }

  function draw() {
    t += 1;
    c.clearRect(0, 0, W, H);
    for (const p of bits) {
      if (!still) {
        p.y += theme === 'summer' ? -p.s * .3 : p.s * .8;
        p.x += Math.sin(t / 60 + p.a) * .3; p.a += .004;
      }
      if (theme === 'christmas' && p.y > floor(p.x)) {
        if (pile[index(p.x)] < 14) for (let d = -2; d <= 2; d++) add(p.x + d * CELL, (3 - Math.abs(d)) * 1.1);
        Object.assign(p, make(false));
      }
      if (p.y < -25 || p.y > H + 20) Object.assign(p, make(false), theme === 'summer' ? { y: H } : {});
      if (theme === 'christmas') circle(p.x, p.y, p.r, '#fff', '#9db8e0');
      else if (theme === 'winter') crystal(p);
      else circle(p.x, p.y, p.r, 'rgba(255,170,40,.35)');
    }
    if (theme === 'christmas') {
      physics();
      c.beginPath(); c.moveTo(0, H);
      pile.forEach((h, i) => c.lineTo(i * CELL, H - h));
      c.lineTo(W, H);
      const snow = c.createLinearGradient(0, H - 70, 0, H);
      snow.addColorStop(0, '#fff'); snow.addColorStop(1, '#d6e6fa');
      c.fillStyle = snow; c.fill(); c.strokeStyle = '#9db8e0'; c.stroke();
      spray.forEach(p => circle(p.x, p.y, p.r, '#fff', '#9db8e0'));
      balls.forEach(snowball);
    }
    if (theme === 'summer') summer();
    requestAnimationFrame(draw);
  }

  // Move to kick snow, drag to scoop or grab a ball, release to throw, double-click to burst.
  const ballAt = e => balls.find(b => Math.hypot(e.clientX - b.x, e.clientY - b.y) < b.r + 6);
  const busyArea = e => e.target.closest('a,button,input,select,textarea,label,summary,table,dialog,nav,pre,[draggable],.box');

  addEventListener('pointermove', e => {
    if (theme !== 'christmas') return;
    const x = e.clientX, y = e.clientY, vx = last ? x - last.x : 0, vy = last ? y - last.y : 0;
    last = { x, y };
    if (held) {
      held.x = x; held.y = Math.min(y, H - held.r);
      held.vx = Math.max(-25, Math.min(25, vx)); held.vy = Math.max(-25, Math.min(25, vy));
      held.spin += vx / held.r;
      return;
    }
    const speed = Math.hypot(vx, vy), i = index(x);
    if (y > floor(x) - 8 && speed > 3 && pile[i] > 2) {
      const take = Math.min(pile[i], speed * .4);
      pile[i] -= take;
      kick(x, floor(x) - 4, vx, vy, Math.ceil(take / 2));
    }
    balls.forEach(b => { if (Math.hypot(x - b.x, y - b.y) < b.r) { b.vx += vx * .25; b.vy += vy * .15 - 1; } });
  });
  addEventListener('pointerdown', e => {
    if (theme !== 'christmas' || e.button || busyArea(e)) return;
    held = ballAt(e);
    if (!held && e.clientY > floor(e.clientX) - 30 && balls.length < 15) {
      const i = index(e.clientX);
      for (let d = -3; d <= 3; d++) if (pile[i + d]) pile[i + d] *= .4;
      balls.push(held = { x: e.clientX, y: e.clientY, r: 14, vx: 0, vy: 0, spin: 0 });
    }
    if (held) e.preventDefault();
    last = { x: e.clientX, y: e.clientY };
  });
  addEventListener('pointerup', () => held = null);
  addEventListener('pointercancel', () => held = null);
  addEventListener('dblclick', e => {
    const b = theme === 'christmas' && ballAt(e);
    if (!b) return;
    balls = balls.filter(x => x !== b);
    kick(b.x, b.y, 0, -8, Math.round(b.r * 2));
  });

  function choose(value) {
    choice = value;
    picker.querySelectorAll('button').forEach(b => {
      const on = b.dataset.value === value;
      b.setAttribute('aria-pressed', on);
      if (on) toggle.textContent = b.textContent + ' ▾';
    });
    start();
  }
  picker.addEventListener('click', e => {
    const value = e.target.dataset.value;
    if (!value) return;
    try { localStorage.setItem('season', value); } catch {}
    picker.parentElement.open = false;
    choose(value);
  });
  addEventListener('click', e => { if (!e.target.closest('.theme')) picker.parentElement.open = false; });
  addEventListener('resize', resize);
  const saved = read();
  choose(['auto', 'christmas', 'winter', 'summer', 'off'].includes(saved) ? saved : 'auto');
  draw();
})();
~~~~

### FILE: app/templates/ai.html

~~~~
{% extends "base.html" %}{% block content %}
<div class="hero"><h1 data-testid="ai-title">AI Automation</h1><p>AI writes the first draft. A tester checks it.</p></div>
{% if online %}<p class="msg">AI calls are switched off on the public site. Run the project on your computer to use them.</p>{% endif %}
<div class="cards">
  <div class="card stat"><div class="ring" style="--p:{{ (left / limit * 100)|round }}"><b>{{ left }}</b></div><p data-testid="ai-left">{{ left }} of {{ limit }} calls left today</p></div>
  <div class="card"><h2>Calls in the last 24 hours</h2><div class="bars" data-testid="ai-chart">{% for n in hours %}<i style="height:{{ (n / peak * 100)|round }}%" title="{{ n }} calls, {{ 23 - loop.index0 }} h ago"></i>{% endfor %}</div><p>{{ hours|sum }} calls. Oldest on the left, latest on the right.</p></div>
</div>

<h2>Workspace</h2>
<div class="row">{% for id, label in [('tests','Test case generator'),('failure','Failure analyzer')] %}<button type="button" class="tab" data-tab="{{ id }}" data-testid="ai-tab-{{ id }}">{{ label }}</button>{% endfor %}</div>
{% for id, title, label, hint in [
 ('tests', 'Generate test cases', 'Requirement', 'A user logs in with a username and password…'),
 ('failure', 'Analyze a failed test', 'Error log', 'TimeoutError: locator not found…')] %}
<form method="post" action="/ai" class="card ai" data-panel="{{ id }}" style="margin:.75rem 0" {{ 'hidden' if id != (tool or 'tests') }}>
  <input type="hidden" name="tool" value="{{ id }}"><input type="hidden" name="csrf" value="{{ csrf }}">
  <label>{{ label }}<textarea name="text" rows="7" required maxlength="{{ max_input }}" placeholder="{{ hint }}" data-testid="ai-{{ id }}-input">{{ text if tool == id }}</textarea></label>
  <button data-testid="ai-{{ id }}-run">{{ title }}</button>
</form>
{% endfor %}
{% if result %}<article class="card answer"><span class="pill" data-testid="ai-source">{{ source }}</span><div data-testid="ai-result">{{ result|safe }}</div></article>{% endif %}

<h2>How a request travels</h2>
<div class="flow">{% for t, d in [('You','Write a requirement or paste an error'),('Server','Checks login, token and limits'),('Gemini','Writes a draft'),('Safety','Reply is escaped and formatted'),('You again','Verify, edit, run')] %}<div class="card"><span class="pill">{{ loop.index }}</span><h2>{{ t }}</h2><p>{{ d }}</p></div>{% endfor %}</div>

<h2>Who does what</h2>
<div class="scroll"><table><tr><th>Task</th><th>AI</th><th>Tester</th></tr>
{% for t, a, h in [('List test ideas','Drafts','Removes wrong ones, adds missing ones'),('Write a script','Drafts with TODO selectors','Fixes selectors and runs it'),('Read a failure','Suggests a cause','Reproduces and confirms'),('Decide pass or fail','No','Yes')] %}<tr><td>{{ t }}</td><td>{{ a }}</td><td>{{ h }}</td></tr>{% endfor %}</table></div>

<h2>Guide</h2>
{% for title, text in [
 ('What problem it solves','First drafts of test cases take time, and error logs are hard to read when you are new. This gives you a starting point for both.'),
 ('Write a good requirement','Say who does what, and the expected result. Example: a user with a wrong password sees an error and stays on the login page.'),
 ('Analyze a failure well','Paste the error message together with the line of test code that failed.'),
 ('Limits','20 calls in 24 hours, at least 15 seconds apart, one at a time, up to 2,000 characters. The same input reuses the saved answer until the server restarts.'),
 ('Safety','Never paste passwords, keys or personal or company data. Keep .env out of Git. AI can be wrong or invent selectors, so check everything.')] %}
<div class="card" style="margin:.75rem 0"><h2>{{ title }}</h2><p>{{ text }}</p></div>{% endfor %}
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/atom-one-dark.min.css">
<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>
<script>{
window.hljs?.highlightAll();
const tabs = document.querySelectorAll('.tab');
function show(id) {
  document.querySelectorAll('[data-panel]').forEach(p => p.hidden = p.dataset.panel !== id);
  tabs.forEach(t => t.setAttribute('aria-pressed', t.dataset.tab === id));
}
tabs.forEach(t => t.onclick = () => show(t.dataset.tab));
show({{ (tool or 'tests')|tojson }});
let busy = false;
document.querySelectorAll('form.ai').forEach(f => f.addEventListener('submit', e => {
  if (busy) return e.preventDefault();
  busy = true;
  document.querySelectorAll('form.ai button').forEach(b => b.disabled = true);
  f.querySelector('button').textContent = 'Working…';
}));
document.querySelectorAll('.copy').forEach(b => b.onclick = async () => {
  await navigator.clipboard.writeText(b.closest('.code').querySelector('pre').textContent);
  b.textContent = 'Copied';
});
}</script>
{% endblock %}
~~~~

### FILE: app/templates/api.html

~~~~
{% extends "base.html" %}{% block content %}
<div class="hero"><h1 data-testid="api-title">API practice</h1>
<p>A free practice REST API for Postman: CRUD, tokens, query parameters and assertions.</p>
<a class="button" href="/static/postman/hrm-api-lab.json" download data-testid="download-collection">Download Postman collection</a></div>
<h2>Try a request here</h2>
<div class="card" id="play">
  <div class="row"><select id="p-method" data-testid="play-method"><option>GET</option><option>POST</option><option>PUT</option><option>PATCH</option><option>DELETE</option></select>
  <input id="p-path" value="/api/lab/employees?limit=3" data-testid="play-path" style="flex:1"><button id="p-send" data-testid="play-send">Send</button></div>
  <div class="row chips">{% for label, m, path, body in [('List','GET','/api/lab/employees?limit=3',''),('Filter and sort','GET','/api/lab/employees?department=QA&sort=salary&order=desc',''),('Create employee','POST','/api/lab/employees','{"first_name":"Ravi","last_name":"Mehta","email":"ravi@lab.test","department":"QA","salary":55000}'),('Posts of one employee','GET','/api/lab/posts?employee_id=1',''),('Create post','POST','/api/lab/posts','{"employee_id":1,"title":"Hello","body":"My first post"}'),('Change salary','PATCH','/api/lab/employees/1','{"salary":60000}'),('Force a 404','GET','/api/lab/employees/9999','')] %}<button type="button" class="chip" data-m="{{ m }}" data-path="{{ path }}" data-body="{{ body }}">{{ label }}</button>{% endfor %}</div>
  <label><input type="checkbox" id="p-auth" checked data-testid="play-auth"> Send X-API-Key</label>
  <label>JSON body<textarea id="p-body" rows="4" data-testid="play-body"></textarea></label>
  <p id="p-status" data-testid="play-status">No request sent yet.</p>
  <div class="code"><pre id="p-response" data-testid="play-response">The response appears here.</pre></div>
  <p>Postman assertion for this result:</p><div class="code"><pre id="p-assert">Send a request first.</pre></div>
</div>
<script src="/static/js/playground.js?v=1"></script>
<h2>Resources</h2>
<div class="scroll"><table><tr><th>Resource</th><th>Endpoints (after /api/lab)</th><th>Query parameters</th></tr>
<tr><td>Employees</td><td><code>GET POST /employees</code><br><code>GET PUT PATCH DELETE /employees/{id}</code></td><td>search, department, sort, order, page, limit</td></tr>
<tr><td>Posts</td><td><code>GET POST /posts</code><br><code>GET PUT PATCH DELETE /posts/{id}</code></td><td>employee_id, search</td></tr></table></div>
<h2>Practice challenges</h2>
<div class="cards">{% for t, d in [('1. Read','List QA staff, highest salary first. Assert every row is QA.'),('2. Create and chain','Create an employee, save the id, then create a post for it.'),('3. Negative','Get a 401, a 404, a 409 and a 422, and assert each.'),('4. Clean up','Delete what you created and confirm a 404.')] %}<div class="card"><h2>{{ t }}</h2><p>{{ d }}</p></div>{% endfor %}</div>

<h2>Practice lab guide</h2>
<div class="cards">
<div class="card"><h2>Credentials</h2><p><code>POST /api/lab/token</code><br><code>{"username":"lab","password":"lab123"}</code></p><p>Then send <code>Authorization: Bearer &lt;token&gt;</code>, or <code>X-API-Key: {{ key }}</code>.</p></div>
<div class="card"><h2>Run it in Postman</h2><p>Import the file, open the collection and click Run. Each request has assertions in its post-response script.</p><p><a href="/docs">Open Swagger docs</a></p></div>
</div>
<div class="scroll"><table><tr><th>Method</th><th>Path (after /api/lab)</th><th>Success</th><th>Practise</th></tr>
{% for m, p, s, n in [('GET','/employees','200','search, department, sort, order, page, limit'),('GET','/employees/{id}','200','path parameter, 404'),('POST','/employees','201','body, Location header, 409, 422'),('PUT','/employees/{id}','200','full replace'),('PATCH','/employees/{id}','200','partial update, 400'),('DELETE','/employees/{id}','204','empty response'),('POST','/reset','200','restore sample data')] %}
<tr><td><span class="pill">{{ m }}</span></td><td><code>{{ p }}</code></td><td>{{ s }}</td><td>{{ n }}</td></tr>{% endfor %}</table></div>

<div class="card"><h2>Which API key do I use?</h2>
<p>Use <code>{{ key }}</code>. It belongs to this practice app. You do <strong>not</strong> need a Postman API key.</p></div>

<h2>Send your first POST request</h2>
<ol>
<li>In Postman, create a request and choose <strong>POST</strong>.</li>
<li>URL: <code>{{ request.base_url }}api/lab/employees</code></li>
<li>Headers tab: key <code>X-API-Key</code>, value <code>{{ key }}</code>.</li>
<li>Body tab: choose <strong>raw</strong> and <strong>JSON</strong>, then paste the body below.</li>
<li>Click <strong>Send</strong>. Expect <strong>201 Created</strong>. Sending it again gives <strong>409</strong> because the email exists.</li>
</ol>
<div class="code"><pre>{
  "first_name": "Ravi",
  "last_name": "Mehta",
  "email": "ravi@lab.test",
  "department": "QA",
  "salary": 55000
}</pre></div>

<h2>Add assertions</h2>
<p>Paste into Scripts, then Post-response.</p>
<div class="code"><pre>pm.test("Status is 201", () => pm.response.to.have.status(201));
pm.test("Has an id", () => pm.expect(pm.response.json().id).to.be.a("number"));
pm.test("Department is QA", () => pm.expect(pm.response.json().department).to.eql("QA"));
pm.collectionVariables.set("id", pm.response.json().id);</pre></div>

<h2>Then read, change and delete</h2>
<div class="scroll"><table><tr><th>Do this</th><th>Request (after /api/lab)</th><th>Expect</th></tr>
{% for a, r, x in [('Read one','GET /employees/{id}','200'),('Search','GET /employees?search=ra','200'),('Filter and sort','GET /employees?department=QA&sort=salary&order=desc','200'),('Paginate','GET /employees?page=2&limit=3','200'),('Replace, all fields','PUT /employees/{id}','200'),('Change one field: {"salary": 60000}','PATCH /employees/{id}','200'),('Delete','DELETE /employees/{id}','204'),('Read it again','GET /employees/{id}','404'),('Restore sample data','POST /reset','200')] %}<tr><td>{{ a }}</td><td><code>{{ r }}</code></td><td>{{ x }}</td></tr>{% endfor %}</table></div>
<p>PUT, PATCH, DELETE and reset need the same X-API-Key header. GET does not.</p>

<h2 id="behind">What happens behind the scenes</h2>
<p>Postman sends an HTTP request. FastAPI matches the method and path to one Python function in <code>app/routers/lab.py</code>, checks the key or token, validates the input, reads or writes <code>api_lab.db</code> and returns JSON with a status code.</p>
<div class="code"><pre>Postman → FastAPI route → auth check → validation → database → JSON response</pre></div>
<p>GET, POST, PUT, PATCH and DELETE are standard HTTP methods. You pick one in the dropdown beside the URL in Postman. The server decides what each does, using a line above each function:</p>
<div class="code"><pre>@api.post("/employees", status_code=201, dependencies=[Depends(auth)])
def create(body: EmployeeIn, ...):</pre></div>

<h2 id="token">Get your token or key</h2>
<ol><li>Fixed key: add the header <code>X-API-Key: {{ key }}</code>. Nothing to generate.</li>
<li>Or generate a token: POST <code>/api/lab/token</code> with body <code>{"username":"lab","password":"lab123"}</code>.</li>
<li>Copy <code>token</code> from the response.</li>
<li>In your next request open Authorization, choose Bearer Token and paste it.</li>
<li>To skip copying, add this to the token request’s post-response script, then use <code>{% raw %}{{token}}{% endraw %}</code>:</li></ol>
<div class="code"><pre>pm.collectionVariables.set("token", pm.response.json().token);</pre></div>

{% for title, intro, items in [
 ('GET: read data','No key needed. GET never changes data.',[
  ('All employees','GET /employees','','200, with total, page, limit and data'),
  ('One employee (path parameter)','GET /employees/1','','200'),
  ('Search by name (query parameter)','GET /employees?search=ma','','200, matching first or last names'),
  ('Filter by department','GET /employees?department=IT','','200'),
  ('Sort by salary','GET /employees?sort=salary&order=desc','','200, highest first'),
  ('Second page','GET /employees?page=2&limit=2','','200, header X-Total-Count shows the total'),
  ('Missing id','GET /employees/9999','','404'),
  ('Bad limit','GET /employees?limit=500','','422')]),
 ('POST: create data','Needs the key or token. Body tab, raw, JSON.',[
  ('Create an employee','POST /employees','{"first_name":"Ravi","last_name":"Mehta","email":"ravi@lab.test","department":"QA","salary":55000}','201 and a Location header'),
  ('Same email again','POST /employees','the same body','409'),
  ('Missing fields','POST /employees','{"first_name":"Ravi"}','422'),
  ('No key or token','POST /employees','valid body, no auth header','401'),
  ('Unknown field','POST /employees','valid body plus "age": 24','422')]),
 ('PUT: replace a record','Send every field. Needs auth.',[
  ('Replace employee 1','PUT /employees/1','{"first_name":"Maya","last_name":"Iyer","email":"maya@lab.test","department":"IT","salary":70000}','200'),
  ('Only one field','PUT /employees/1','{"salary":1}','422'),
  ('Missing id','PUT /employees/9999','a full body','404')]),
 ('PATCH: change part of a record','Send only what changes. Needs auth.',[
  ('Change salary','PATCH /employees/1','{"salary":60000}','200'),
  ('Change department','PATCH /employees/1','{"department":"HR"}','200'),
  ('Empty body','PATCH /employees/1','{}','400'),
  ('Negative salary','PATCH /employees/1','{"salary":-5}','422')]),
 ('DELETE and reset','Needs auth.',[
  ('Delete employee 2','DELETE /employees/2','','204, empty body'),
  ('Delete it again','DELETE /employees/2','','404'),
  ('Restore sample data','POST /reset','','200')]),
 ('Users and login','The lab user only gets tokens.',[
  ('Lab token','POST /token','{"username":"lab","password":"lab123"}','200'),
  ('Wrong password','POST /token','{"username":"lab","password":"no"}','401')])] %}
<h2>{{ title }}</h2><p>{{ intro }}</p>
{% for name, line, body, expect in items %}<details class="card" style="padding:.8rem 1.25rem;margin:.5rem 0"><summary><strong>{{ name }}</strong> <code>{{ line.replace(' /', ' /api/lab/') }}</code></summary>
{% if body %}<p>Body: <code>{{ body }}</code></p>{% endif %}<p>Expect: {{ expect }}</p>
<div class="code"><pre>pm.test("{{ name }}", () => pm.response.to.have.status({{ expect[:3] }}));</pre></div></details>{% endfor %}
{% endfor %}
<p>The HRM app’s own user (<code>admin</code>) has separate login routes: <code>POST /api/auth/login</code> and <code>/api/auth/logout</code>.</p>

<h2 id="bugs">Bug hunting endpoints</h2>
<p>These are broken on purpose. Assert the correct behaviour and watch the test fail. Base: <code>/api/lab/buggy</code>. No key needed; nothing is saved or deleted.</p>
<div class="scroll"><table><tr><th>Request</th><th>Correct behaviour</th></tr>
{% for r, x in [('GET /employees?department=QA','Only QA, and total matches the rows'),('GET /employees?order=desc','Highest salary first'),('GET /employees/1','salary is a number'),('GET /employees/9999','404'),('POST /employees with {"salary": -5}','422; a valid create returns 201'),('DELETE /employees/1','204, then GET gives 404')] %}<tr><td><code>{{ r }}</code></td><td>{{ x }}</td></tr>{% endfor %}</table></div>
<div class="code"><pre>pm.test("salary is a number", () => pm.expect(pm.response.json().salary).to.be.a("number"));</pre></div>

<h2>Field rules</h2>
<p>Names: 1 to 50 characters. Email: valid and unique. Department: QA, IT, HR, Sales or Finance. Salary: whole number from 0 to 10000000. Extra fields are refused.</p>

<h2>If something fails</h2>
<div class="scroll"><table><tr><th>You see</th><th>Cause and fix</th></tr>
{% for a, b in [('Could not send request','The server is not running. Start it first.'),('401','The key or token is missing or wrong.'),('404','No employee has that id, or the URL is wrong.'),('409','That email is already used. Change it.'),('422','A field is missing or breaks a rule. Read the response body.'),('400','PATCH was sent with an empty object.')] %}<tr><td>{{ a }}</td><td>{{ b }}</td></tr>{% endfor %}</table></div>
{% endblock %}
~~~~

### FILE: app/templates/base.html

~~~~
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
  <title>HRM Practice Hub</title>
  <link rel="icon" href="/static/favicon.svg" type="image/svg+xml">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono&display=swap">
  <link rel="stylesheet" href="/static/css/app.css?v=15">
</head>
<body>
  <nav>
    <b class="brand">HRM Hub</b>
    {% set path = request.url.path %}
    {% for url, id, label, match in [('/','home','Home','/'), ('/automation','automation','UI Automation','/automation'), ('/api-testing','api','API Automation','/api-testing'), ('/quality','quality','Dashboard','/quality'), ('/documentation','docs','Docs','/documentation')] %}
    <a href="{{ url }}" data-testid="nav-{{ id }}" class="{{ 'on' if (path == match if match == '/' else path.startswith(match)) }}">{{ label }}</a>{% endfor %}
    {% if request.session.user %}<a href="/logout" data-testid="nav-logout">Log out</a>{% else %}<a href="/login" data-testid="nav-login">Log in</a>{% endif %}
    <details class="theme">
      <summary id="theme-toggle" data-testid="theme-select">Theme</summary>
      <div id="theme-menu">
        <button type="button" data-value="auto" data-testid="theme-auto">Auto</button>
        <button type="button" data-value="christmas" data-testid="theme-christmas">Christmas</button>
        <button type="button" data-value="winter" data-testid="theme-winter">Winter</button>
        <button type="button" data-value="summer" data-testid="theme-summer">Summer</button>
        <button type="button" data-value="off" data-testid="theme-off">No effects</button>
      </div>
    </details>
  </nav>
  <main>{% block content %}{% endblock %}</main>
  <footer>
    <div class="cols">
      <div><b class="brand">HRM Hub</b><p>A practice app for UI, API and AI-assisted testing.</p></div>
      {% for title, links in [('Practice', [('UI automation','/automation'),('API testing','/api-testing'),('AI automation','/ai')]),
        ('API', [('Swagger docs','/docs'),('API reference','/redoc'),('Postman collection','/static/postman/hrm-api-lab.json')]),
        ('Learn', [('Playwright','https://playwright.dev/python/'),('Postman docs','https://learning.postman.com/'),('FastAPI','https://fastapi.tiangolo.com/'),('Gemini API','https://ai.google.dev/')]),
        ('Account', [('Log out','/logout') if request.session.user else ('Log in','/login')])] %}
      <div><h4>{{ title }}</h4>{% for label, url in links %}<a href="{{ url }}">{{ label }}</a>{% endfor %}</div>{% endfor %}
    </div>
    {% set s = site() %}
    <div class="bottom" data-testid="credits">
      <span>© 2026 HRM Practice Hub. Sample data only.</span>
      <span>Built by <strong>{{ s.name or 'the project owner' }}</strong> with Claude. No hand-written code.</span>
      <span class="row">{% if s.github %}<a href="{{ s.github }}" target="_blank" rel="noopener" data-testid="owner-github">GitHub profile</a>{% endif %}{% if s.chat %}<a href="{{ s.chat }}" target="_blank" rel="noopener">Build chat</a>{% endif %}<a href="#">Back to top</a></span>
    </div>
  </footer>
  <canvas id="season" aria-hidden="true"></canvas>
  <div id="season-hint" data-testid="snow-hint" hidden>Move through the snow to kick it. Drag to scoop a ball and throw it. Double-click a ball to burst it.
    <button type="button" id="hint-close" aria-label="Close tip" data-testid="snow-hint-close">✕</button></div>
  <script src="/static/js/themes.js?v=5"></script>
  <script src="/static/js/motion.js?v=3"></script>
  <script src="/static/js/router.js?v=1"></script>
</body>
</html>
~~~~

### FILE: app/templates/dashboard.html

~~~~
{% extends "base.html" %}{% block content %}
<h1 data-testid="dashboard-title">Dashboard</h1>
<p>Signed in as {{ request.session.user }}. <a href="/logout" data-testid="logout">Log out</a></p>
<p><a href="/employees" data-testid="link-employees">Employees</a> and <a href="/leave" data-testid="link-leave">leave</a></p>
<h2 data-testid="employee-count">{{ employees|length }} employees</h2>
<div class="scroll"><table data-testid="employee-table">
  <tr><th>Name</th><th>Department</th><th>Job title</th></tr>
  {% for e in employees %}<tr><td>{{ e.first_name }} {{ e.last_name }}</td><td>{{ e.department }}</td><td>{{ e.job_title }}</td></tr>{% endfor %}
</table></div>
{% endblock %}
~~~~

### FILE: app/templates/documentation.html

~~~~
{% extends "base.html" %}{% block content %}
<div class="hero"><h1 data-testid="docs-title">Project documentation</h1>
<p>Give this file to any AI assistant to explain the whole project.</p>
<a class="button" href="/static/docs/HRM_Practice_Hub_Documentation.md" download data-testid="download-docs">Download documentation</a></div>
<article class="card answer" id="doc" style="max-width:none;overflow-wrap:anywhere">Loading…</article>
<script src="https://cdn.jsdelivr.net/npm/marked@12.0.2/marked.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/dompurify@3.2.4/dist/purify.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/mermaid@11.4.1/dist/mermaid.min.js"></script>
<script>{
(async () => {
  const box = document.getElementById('doc');
  try {
    const text = await (await fetch('/static/docs/HRM_Practice_Hub_Documentation.md')).text();
    box.innerHTML = DOMPurify.sanitize(marked.parse(text));
    box.querySelectorAll('table').forEach(t => { const d = document.createElement('div'); d.className = 'scroll'; t.before(d); d.append(t); });
    box.querySelectorAll('pre').forEach(p => p.parentElement.classList.add('plain'));
    box.querySelectorAll('pre code.language-mermaid').forEach(c => { const p = c.parentElement; p.className = 'mermaid'; p.textContent = c.textContent; });
    mermaid.initialize({ startOnLoad: false, theme: matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'default' });
    await mermaid.run({ nodes: box.querySelectorAll('.mermaid') });
  } catch (e) { if (box.textContent === 'Loading…') box.textContent = 'Could not display it here. Use the download button.'; }
})();
}</script>
{% endblock %}
~~~~

### FILE: app/templates/framework.html

~~~~
{% extends "base.html" %}{% block content %}
<div class="hero"><h1 data-testid="framework-title">Automation framework</h1>
<p>UI automation with Python, pytest, Playwright and the Page Object Model.</p>
{% if has_report %}<a class="button" href="/framework/report" data-testid="full-report">Open full HTML report</a>{% endif %}</div>
<div class="cards">{% for n, l in [(results|length,'tests'),(passed,'passed'),(failed,'failed')] %}<div class="card" style="text-align:center"><h1>{{ n }}</h1><p>{{ l }}</p></div>{% endfor %}</div>
<p><span class="pill">{{ source }}</span> Tests in the planted bugs file are meant to fail.</p>
<div class="scroll" style="max-height:30rem;overflow:auto"><table data-testid="results"><tr><th>Test</th><th>File</th><th>Seconds</th><th>Result</th></tr>
{% for r in results %}<tr><td>{{ r.name }}</td><td>{{ r.file }}</td><td>{{ r.time }}</td><td style="color:{{ '#1f9d55' if r.status == 'passed' else '#e5484d' }};font-weight:700">{{ r.status }}{{ ' (planted bug)' if r.planted and r.status == 'failed' }}</td></tr>{% endfor %}</table></div>
<h2>How a run works</h2>
<div class="cards">{% for t, d in [('Start','conftest.py starts the app if needed and logs in once.'),('Act','Page objects click and type.'),('Assert','Tests check results with automatic waiting.'),('Report','HTML, JUnit XML, screenshots, traces and defects.md.')] %}<div class="card"><h2>{{ t }}</h2><p>{{ d }}</p></div>{% endfor %}</div>
<h2>Run it</h2>
<div class="code"><pre>powershell -ExecutionPolicy Bypass -File .\automation\run.ps1
powershell -ExecutionPolicy Bypass -File .\automation\run.ps1 bug</pre></div>
<p>Each run replaces the results, so run the default suite last to show passing tests.</p>
<h2>The code</h2>
{% for f in files %}<h2><code>{{ f.path }}</code></h2><div class="code"><pre style="max-height:22rem;overflow:auto">{{ f.text }}</pre></div>{% endfor %}
{% endblock %}
~~~~

### FILE: app/templates/home.html

~~~~
{% extends "base.html" %}{% block content %}
<div class="hero"><h1>A practice HR app, built to be tested</h1>
<p>One project for UI automation, API testing and AI-assisted testing.</p>
{% if request.session.user %}<a class="button" href="/logout" data-testid="home-logout">Log out</a>{% else %}<a class="button" href="/login" data-testid="home-login">Log in</a>
<p>Demo account: <code>admin</code> / <code>admin123</code></p>{% endif %}</div>
{% for tag, title, text, points, art, url in [
 ('UI automation','A screen made for real tests','An HR style app with stable test IDs, fake data and every common control.',['Employee and leave CRUD','Dropdowns, popups, frames, drag and drop','Planted bugs your assertions should catch'],['Employees','+ Add employee','Asha · QA · Edit','Ben · HR · Delete'],'/automation'),
 ('API testing','Practise with Postman','A separate database, so you can create and delete freely.',['GET, POST, PUT, PATCH, DELETE','Token and API key login','Ready collection with assertions'],['POST /api/lab/employees','201 Created','"salary": 55000','✓ status is 201'],'/api-testing'),
 ('AI automation','A drafting partner for testers','AI writes a first draft and you check it.',['Test cases from a requirement','Likely causes of a failed test','Daily limit to protect the API key'],['Requirement','Generate test cases','1. Valid login','2. Wrong password'],'/ai'),
 ('Framework','Tests that run by themselves','Python, pytest and Playwright using the Page Object Model.',['Smoke, functional and bug suites','HTML report and defect log','Runs in GitHub Actions'],['pytest -m "not bug"','✓ test_create','✓ test_delete','HTML report ready'],'/framework')] %}
<div class="story">
  <div class="scene" aria-hidden="true"><div class="screen"><div class="dots"><i></i><i></i><i></i></div>{% for line in art %}<div class="line">{{ line }}</div>{% endfor %}</div></div>
  <div><span class="pill">{{ tag }}</span><h2>{{ title }}</h2><p>{{ text }}</p><ul>{% for p in points %}<li>{{ p }}</li>{% endfor %}</ul><a href="{{ url }}">Explore {{ tag }} →</a></div>
</div>
{% endfor %}
<div class="hero"><h2>How it fits together</h2><p>Six steps from first click to shared report. Pick one.</p></div>
{% set steps = [('Explore', 'Learn the app like a user', 'Open the UI pages and try every control. Note what should happen.', ['Add an employee', 'Trigger each popup', 'Spot a planted bug']), ('Design', 'Write test cases first', 'Turn behaviour into positive, negative and edge cases.', ['Valid login', 'Wrong password', 'Empty fields']), ('Automate UI', 'Let Playwright click for you', 'Page objects hold the actions and tests hold the checks.', ['pages/login_page.py', 'tests/test_login.py', 'run.ps1']), ('Test the API', 'Check the layer underneath', 'pytest and requests call the same data the screens use.', ['201 on create', '409 on duplicate', '401 without token']), ('Measure', 'Read the dashboard', 'Compare results by area and watch response times under load.', ['Pass and fail counts', '95th percentile', 'Slowest tests']), ('Share', 'Publish your work', 'Push to GitHub so the UI tests run automatically.', ['git commit', 'GitHub Actions', 'Download the report'])] %}
<div class="steps">{% for n, t, d, items in steps %}<button type="button" data-step="{{ loop.index0 }}" data-testid="step-{{ loop.index }}" aria-pressed="{{ 'true' if loop.first else 'false' }}">{{ loop.index }}. {{ n }}</button>{% endfor %}</div>
<div class="progress"><i id="bar" style="width:16.6%"></i></div>
{% for n, t, d, items in steps %}<div class="journey" data-panel="{{ loop.index0 }}" {{ 'hidden' if not loop.first }}>
  <div><h2>{{ t }}</h2><p>{{ d }}</p></div>
  <div class="cards">{% for x in items %}<div class="card">✓ {{ x }}</div>{% endfor %}</div></div>{% endfor %}
<h2 style="text-align:center">Try a challenge</h2>
<div class="cards">{% for t, d, url in [('Bug hunt','Find all 8 UI defects.','/automation/bugs'),('CRUD race','Add, edit and delete an employee by script.','/automation/employees'),('Status codes','Make the API return 409, then 422.','/api-testing'),('Stress it','Run a load test and explain the p95.','/quality')] %}<a class="card" href="{{ url }}"><h2>{{ t }}</h2><p>{{ d }}</p><span class="pill">Start →</span></a>{% endfor %}</div>
<script>{
document.querySelectorAll('[data-step]').forEach(b => b.onclick = () => {
  document.querySelectorAll('[data-step]').forEach(x => x.setAttribute('aria-pressed', x === b));
  document.querySelectorAll('[data-panel]').forEach(p => p.hidden = p.dataset.panel !== b.dataset.step);
  document.getElementById('bar').style.width = (+b.dataset.step + 1) / 6 * 100 + '%';
});
}</script>
<div class="hero"><h2>Live from this app</h2></div>
<div class="kpis-home" id="stats">{% for k, label in [('employees','employees right now'),('ui','UI test functions'),('api','API test functions'),('routes','API routes')] %}<div class="card"><h1 data-stat="{{ k }}">–</h1><p>{{ label }}</p></div>{% endfor %}</div>
<div class="hero"><h2>What are you learning?</h2><p>Pick a tool and copy a first script.</p></div>
<div class="card" id="starter"><div class="steps">{% for k, label in [('pw','Playwright'),('se','Selenium Python'),('java','Selenium Java'),('pm','Postman')] %}<button type="button" data-kit="{{ k }}" data-testid="kit-{{ k }}">{{ label }}</button>{% endfor %}</div>
<div class="code"><header>starter<button type="button" class="copy">Copy</button></header><pre></pre></div></div>
<div class="hero"><h2>Quick skill check</h2><p>Five questions. No login.</p></div>
<div class="card" id="quiz" data-testid="quiz"><p id="q-count"></p><h2 id="q-text"></h2><div id="q-options" class="steps"></div><p id="q-note"></p><button type="button" id="q-next" hidden>Next</button></div>
<div class="hero"><h2>Learning path</h2></div>
<ol class="road">{% for t, d, url in [('Manual testing','Explore every screen and note expected results.','/automation/employees'),('Locators','Find controls by test ID, role and text.','/automation/forms'),('UI automation','Automate login, forms and popups.','/automation/actions'),('API testing','Send requests and write assertions.','/api-testing'),('Frameworks','Add page objects, fixtures and reports.','/quality'),('AI assistance','Draft cases, then verify them.','/ai')] %}<li><a class="card" href="{{ url }}"><b>{{ t }}</b><span>{{ d }}</span></a></li>{% endfor %}</ol>
<div class="hero"><h2>Questions</h2></div>
{% for q, a in [('Do I need to pay or sign up?','No. Use the demo account.'),('Which tools work with it?','Any browser automation tool, and any API client.'),('Is my data kept?','On the live site data is temporary and shared. Do not enter real information.'),('Can I break it?','Practise freely. The API lab has a reset request.')] %}<details class="card faq"><summary>{{ q }}</summary><p>{{ a }}</p></details>{% endfor %}
<script src="/static/js/home.js?v=1"></script>
{% endblock %}
~~~~

### FILE: app/templates/hub.html

~~~~
{% extends "base.html" %}{% block content %}
<link rel="stylesheet" href="/static/css/hub.css?v=2">
<div class="hub">
<aside>
  {% for key, label in sections.items() %}<a href="/automation/{{ key }}" data-testid="menu-{{ key }}" class="{{ 'on' if key == section }}">{{ label }}</a>{% endfor %}
  <a href="/logout" data-testid="logout">Log out</a>
</aside>
<section>
<h1 data-testid="page-title">{{ sections[section] }}</h1>
{% if msg %}<p class="msg" role="status" data-testid="message">{{ msg }}</p>{% endif %}

{% if section == "employees" %}
<form class="toolbar"><input name="q" value="{{ q }}" placeholder="Name or department" data-testid="search-input"><button data-testid="search-button">Search</button><a href="/automation/employees" data-testid="search-reset">Reset</a></form>
<form class="tools" method="post" action="/automation/employees/sample"><button data-testid="load-sample-employees">Load sample employees</button></form>
<h2>{{ 'Edit' if editing else 'Add' }} employee</h2>
<form method="post" action="/automation/employees" class="grid">
  <input type="hidden" name="id" value="{{ editing.id if editing else 0 }}">
  {% for f, label in [('first_name','First name'),('last_name','Last name'),('email','Email'),('job_title','Job title')] %}
  <label>{{ label }}<input name="{{ f }}" type="{{ 'email' if f == 'email' else 'text' }}" required value="{{ editing[f] if editing }}" data-testid="emp-{{ f }}"></label>{% endfor %}
  <label>Department<select name="department" data-testid="emp-department">{% for d in ['QA','HR','IT','Sales','Finance'] %}<option {{ 'selected' if editing and editing.department == d }}>{{ d }}</option>{% endfor %}</select></label>
  <label>Custom department (optional)<input name="custom_department" maxlength="40" placeholder="Overrides the list" value="{{ editing.department if editing and editing.department not in ['QA','HR','IT','Sales','Finance'] }}" data-testid="emp-custom-department"></label>
  <button data-testid="emp-save">Save employee</button>
</form>
<div class="scroll"><table id="people" data-testid="employee-table">
  <thead><tr><th><button type="button" id="sort" data-testid="sort-name">Name ↕</button></th><th>Email</th><th>Department</th><th>Job title</th><th>Actions</th></tr></thead>
  <tbody>{% for e in employees %}<tr data-testid="employee-row"><td>{{ e.first_name }} {{ e.last_name }}</td><td>{{ e.email }}</td><td>{{ e.department }}</td><td>{{ e.job_title }}</td>
  <td class="actions-cell"><div><a href="?edit={{ e.id }}" data-testid="edit-{{ e.id }}">Edit</a><form method="post" action="/automation/employees/{{ e.id }}/delete" onsubmit="return confirm('Delete this employee?')"><button data-testid="delete-{{ e.id }}">Delete</button></form></div></td></tr>
  {% else %}<tr><td colspan="5">No employees found.</td></tr>{% endfor %}</tbody>
</table></div>

{% elif section == "leave" %}
<form class="tools" method="post" action="/automation/leave/sample"><button data-testid="load-sample-leave">Load sample leave requests</button></form>
<form method="post" action="/automation/leave" class="grid">
  <label>Employee<select name="employee_id" required data-testid="leave-employee">{% for id, n in names.items() %}<option value="{{ id }}">{{ n }}</option>{% endfor %}</select></label>
  <label>Start date<input type="date" name="start_date" required data-testid="leave-start"></label>
  <label>End date<input type="date" name="end_date" required data-testid="leave-end"></label>
  <label>Reason<textarea name="reason" required data-testid="leave-reason"></textarea></label>
  <button data-testid="leave-submit">Request leave</button>
</form>
<div class="scroll"><table data-testid="leave-table"><tr><th>Employee</th><th>Dates</th><th>Reason</th><th>Status</th><th>Actions</th></tr>
{% for l in leaves %}<tr data-testid="leave-row"><td>{{ names.get(l.employee_id) }}</td><td>{{ l.start_date }} to {{ l.end_date }}</td><td>{{ l.reason }}</td><td data-testid="status-{{ l.id }}">{{ l.status }}</td><td class="actions-cell"><div>{% for s, t in [('approved','Approve'),('rejected','Reject')] %}<form method="post" action="/automation/leave/{{ l.id }}/{{ s }}"><button data-testid="{{ s }}-{{ l.id }}">{{ t }}</button></form>{% endfor %}</div></td></tr>{% endfor %}
</table></div>

{% elif section == "forms" %}
<form id="demo" class="grid">
  <label>Text<input name="text" data-testid="text"></label>
  <label>Password<input type="password" name="password" data-testid="password"></label>
  <label>Number<input type="number" name="number" data-testid="number"></label>
  <label>Date<input type="date" name="date" data-testid="date"></label>
  <label>Text area<textarea name="area" data-testid="textarea"></textarea></label>
  <label>Dropdown<select name="country" data-testid="dropdown"><option value="">Choose</option><option>India</option><option>Japan</option><option>Philippines</option></select></label>
  <label>Multi select<select name="skills" multiple data-testid="multiselect"><option>Python</option><option>Java</option><option>SQL</option></select></label>
  <label>Auto suggest<input name="city" list="cities" data-testid="autosuggest"><datalist id="cities"><option>Ludhiana<option>Delhi<option>Mumbai</datalist></label>
  <fieldset><legend>Checkboxes</legend>{% for c in ['Reading','Music','Sports'] %}<label><input type="checkbox" name="hobby" value="{{ c }}" data-testid="check-{{ c|lower }}"> {{ c }}</label>{% endfor %}</fieldset>
  <fieldset><legend>Radio buttons</legend>{% for r in ['Full time','Part time'] %}<label><input type="radio" name="type" value="{{ r }}" data-testid="radio-{{ loop.index }}"> {{ r }}</label>{% endfor %}</fieldset>
  <label>Slider<input type="range" name="slider" data-testid="slider"></label>
  <label>File upload<input type="file" name="file" multiple data-testid="upload"></label>
  <label>Read only<input value="Cannot edit" readonly data-testid="readonly"></label>
  <label>Disabled<input disabled data-testid="disabled"></label>
  <button data-testid="form-submit">Submit form</button><button type="reset" data-testid="form-reset">Reset form</button>
</form>
<pre id="out" data-testid="form-result"></pre>

{% elif section == "actions" %}
<div class="row">{% for id, t in [('single','Click'),('double','Double click'),('context','Right click'),('alert','Show alert'),('confirm','Show confirm'),('prompt','Show prompt'),('delay','Show delayed button'),('enable','Enable in 3 seconds'),('toast','Show toast'),('window','Open new window')] %}<button id="{{ id }}" data-testid="btn-{{ id }}">{{ t }}</button>{% endfor %}
<button id="target" disabled data-testid="btn-target">Disabled button</button></div>
<div id="later"></div><p id="result" data-testid="action-result">No action yet</p>
<div class="tip" tabindex="0" data-testid="hover">Hover over me<span data-testid="tooltip">Tooltip text</span></div>
<p><a href="/" target="_blank" data-testid="new-tab">Open new tab</a> · <a download="sample.txt" href="data:text/plain,Practice%20file" data-testid="download">Download file</a></p>

{% elif section == "bugs" %}
<p>Every card below has a deliberate defect. Write a test for the requirement; it should fail.</p>
<div class="cards">
<div class="card"><h2>BUG-01 Cart total</h2><p>Requirement: total equals 120 + 80.</p><p>Total: <strong data-testid="bug-total">210</strong></p></div>
<div class="card"><h2>BUG-02 Counter</h2><p>Requirement: each click adds 1.</p><button id="b-count" data-testid="bug-count-btn">Add</button> <strong id="b-num" data-testid="bug-count">0</strong></div>
<div class="card"><h2>BUG-03 Email check</h2><p>Requirement: reject an email without @.</p><input id="b-mail" data-testid="bug-email"><button id="b-send" data-testid="bug-email-btn">Subscribe</button><p id="b-msg" data-testid="bug-email-msg"></p></div>
<div class="card"><h2>BUG-04 Select all</h2><p>Requirement: ticks every box.</p><label><input type="checkbox" id="b-all" data-testid="bug-all"> Select all</label>{% for i in [1,2,3] %}<label><input type="checkbox" class="b-item" data-testid="bug-item-{{ i }}"> Item {{ i }}</label>{% endfor %}</div>
<div class="card"><h2>BUG-05 Spelling</h2><p>Requirement: button reads “Submit”.</p><button data-testid="bug-label">Sumbit</button></div>
<div class="card"><h2>BUG-06 Password</h2><p>Requirement: characters are hidden.</p><input type="text" data-testid="bug-password" value="secret123"></div>
<div class="card"><h2>BUG-07 Sorting</h2><p>Requirement: numbers sort low to high.</p><button id="b-sort" data-testid="bug-sort-btn">Sort</button><ul id="b-list" data-testid="bug-list"><li>100</li><li>9</li><li>25</li></ul></div>
<div class="card"><h2>BUG-08 Save button</h2><p>Requirement: saving shows “Saved”.</p><button id="b-save" data-testid="bug-save">Save</button><p id="b-saved" data-testid="bug-save-msg"></p></div>
</div>
{% else %}
<h2>Modal</h2><button id="open" data-testid="modal-open">Open modal</button>
<dialog id="modal" data-testid="modal"><p>This is a modal.</p><button id="close" data-testid="modal-close">Close</button></dialog>
<h2>Tabs</h2><div class="row"><button data-tab="Personal details" data-testid="tab-1">Personal</button><button data-tab="Job details" data-testid="tab-2">Job</button></div><p id="panel" data-testid="tab-panel">Personal details</p>
<h2>Accordion</h2><details data-testid="accordion"><summary>Company policy</summary><p>Hidden policy text.</p></details>
<h2>Drag and drop</h2><div class="row"><div id="drag" class="box" draggable="true" data-testid="drag">Drag me</div><div id="drop" class="box" data-testid="drop">Drop here</div></div>
<h2>Dynamic elements</h2><button id="add" data-testid="add-item">Add item</button> <button id="remove" data-testid="remove-item">Remove item</button><ul id="list" data-testid="item-list"></ul>
<h2>Loading</h2><button id="load" data-testid="load">Load data</button><p id="loaded" data-testid="load-result"></p>
<h2>Iframe</h2><iframe title="Practice frame" data-testid="iframe" srcdoc="<input placeholder='Inside iframe' data-testid='frame-input'> <button onclick=&quot;this.textContent='Clicked'&quot;>Frame button</button>"></iframe>
<h2>Shadow DOM</h2><div id="shadow" data-testid="shadow-host"></div>
<h2>Scrolling</h2><div class="box long" data-testid="scroll-box">{% for i in range(1, 31) %}<p>Row {{ i }}</p>{% endfor %}</div>
{% endif %}
<div class="card" id="mission" data-section="{{ section }}" data-testid="mission">
<h2>Your practice tasks for this screen</h2>
{% set tasks = {'employees':['Add an employee and assert the message','Edit that row and assert the new value','Delete it and accept the confirm popup','Search and count the rows'],'leave':['Request leave with valid dates','Approve it and assert the status','Try an end date before the start'],'forms':['Fill every input type','Select two options in the multi select','Submit and assert the printed result'],'actions':['Handle alert, confirm and prompt','Wait for the delayed button without sleep','Switch to the new window'],'widgets':['Type inside the iframe','Reach the shadow DOM input','Drag and drop, then assert'],'bugs':['Write one test per bug','Run them and read the failures','Write a short bug report']} %}
{% for t in tasks[section] %}<label class="task"><input type="checkbox" data-task="{{ loop.index }}"> {{ t }}</label>{% endfor %}
<div class="progress"><i></i></div><p></p></div>
</section></div>
<script src="/static/js/mission.js?v=1"></script>
<script src="/static/js/hub.js?v=2"></script>
{% endblock %}
~~~~

### FILE: app/templates/login.html

~~~~
{% extends "base.html" %}{% block content %}
<div class="card login-card">
<h1>Log in</h1>
{% if error %}<p class="error" role="alert" data-testid="login-error">{{ error }}</p>{% endif %}
<form method="post" action="/login">
  <label>Username <input name="username" required data-testid="login-username"></label>
  <label>Password <input name="password" type="password" required data-testid="login-password"></label>
  <button data-testid="login-submit">Log in</button>
</form>
</div>
{% endblock %}
~~~~

### FILE: app/templates/quality.html

~~~~
{% extends "base.html" %}{% block content %}
<link rel="stylesheet" href="/static/css/quality.css?v=3">
<div id="dash">
<header class="hero"><h1 data-testid="quality-title">Quality dashboard</h1><p>The test framework: how it works, run it, see results and what is still untested.</p><span class="pill" id="source">Loading…</span></header>
<div class="tabs noexport">{% for id, label in [('how','1. How it works'),('tests','2. Run tests'),('charts','3. Results'),('cover','4. Coverage'),('code','5. Code')] %}<button type="button" class="tab" data-view="{{ id }}" data-testid="view-{{ id }}">{{ label }}</button>{% endfor %}</div>
<div data-pane="how">
<h2 id="framework" data-testid="framework-title">How the data is produced</h2>
<div class="flow">{% for t, d in [('1. Write','Tests live in automation/ and api_automation/. Shared steps go in page objects and fixtures.'),('2. Discover','Every test file and function is read from disk, so new ones appear here by themselves.'),('3. Run','Press Run on the Tests tab, or use run.ps1. pytest drives a browser or calls the API.'),('4. Report','Results feed the charts, HTML reports and history.'),('5. Cover','Screens, test IDs and API routes are compared with the test code.')] %}<div class="card"><h2>{{ t }}</h2><p>{{ d }}</p></div>{% endfor %}</div>
<div class="card"><h2>Add a feature to the framework</h2><ol><li>Give each new control a data-testid, or add the API route.</li><li>Open Coverage: the new item shows as not covered.</li><li>Add a page object method and a test. The Tests tab lists it at once.</li><li>Run it. The item turns covered and the charts update.</li></ol></div>
<h2>Words used here</h2>
<div class="cards">{% for t, d in [('Median','Half of the requests were faster than this.'),('95th percentile','95 of every 100 requests were faster than this. It shows the slow ones.'),('Requests per second','How many requests finished each second.'),('Planted bug','A deliberate defect, so a test has something to catch.')] %}<div class="card"><h2>{{ t }}</h2><p>{{ d }}</p></div>{% endfor %}</div>
<h2>Run the UI framework</h2>
<div class="code"><pre>powershell -ExecutionPolicy Bypass -File .\automation\run.ps1
powershell -ExecutionPolicy Bypass -File .\automation\run.ps1 bug</pre></div>
{% if has_report %}<p><a href="/framework/report" data-testid="full-report">Open the full UI HTML report</a></p>{% endif %}
</div>
<div data-pane="tests" hidden>
<div class="row noexport"><button data-run="ui" data-testid="run-ui">▶ Run all UI tests</button><button data-run="api" data-testid="run-all">▶ Run all API tests</button><span class="pill" id="run-state" data-testid="run-state">Ready</span></div>
{% if not request.session.user %}<p><a href="/login">Log in</a> to run tests.</p>{% endif %}
<div class="row chips"><button type="button" class="chip" data-filter="">All</button><button type="button" class="chip" data-filter="ui">UI</button><button type="button" class="chip" data-filter="api">API</button><input id="find" placeholder="Search tests" data-testid="test-search"></div>
<div class="suites" id="studio" data-testid="studio"></div>
</div>
<div data-pane="charts" hidden>
<div class="actions noexport"><button id="dl-html" data-testid="download-html">HTML report</button><a class="button" href="/quality/report.csv" data-testid="download-csv">CSV</a><a class="button" href="/quality/report.json" data-testid="download-json">JSON</a><button onclick="print()" data-testid="print">PDF / Print</button></div>
<div class="kpis" id="kpis"></div>
{% macro live(id, title, x) %}<div class="panel"><h2>{{ title }}</h2><div class="axes"><span><b>X axis:</b> {{ x }}</span><span><b>Y axis:</b> records in the app now</span></div><div id="{{ id }}"></div></div>{% endmacro %}
<div class="pair">{{ live("live-dept", "Employees by department, live", "department") }}{{ live("live-leave", "Leave by status, live", "status") }}</div>
{% macro panel(id, title, what, x, y) %}
<div class="panel"><h2>{{ title }}</h2><p>{{ what }}</p>
<div class="axes"><span><b>X axis:</b> {{ x }}</span><span><b>Y axis:</b> {{ y }}</span></div>
<div id="{{ id }}" data-testid="chart-{{ id }}"></div><p class="insight" id="{{ id }}-note"></p></div>
{% endmacro %}
{{ panel('ui', '1. UI tests by area', 'Compares screens of the app. Red in “planted bugs” is expected. Red elsewhere needs investigation.', 'test area', 'number of tests') }}
{{ panel('api', '2. Latest API results by section', 'The most recent run of each API section.', 'API section', 'number of tests') }}
{{ panel('history', '3. API runs over time', 'Compares one run with the next, to see whether results changed.', 'run, oldest on the left', 'number of tests') }}
<div class="panel noexport"><h2>Run a load test</h2><p>Several virtual users call <code>GET /api/lab/employees</code> at the same time.</p>
{% if request.session.user %}<div class="row"><label>Users at once <input id="users" type="number" value="5" min="1" max="20" data-testid="load-users"></label><label>Total requests <input id="total" type="number" value="50" min="10" max="200" data-testid="load-requests"></label><button id="start" data-testid="load-start">Start load test</button></div>{% else %}<p><a href="/login">Log in</a> to run one.</p>{% endif %}<p id="load-note"></p></div>
<div class="kpis" id="load-kpis"></div>
{{ panel('line', '4. Response time of each request', 'The latest load test. The dashed lines show the median and the 95th percentile.', 'request number, in order of completion', 'response time in milliseconds') }}
{{ panel('spread', '5. How response times are spread', 'Tall bars on the left mean most requests were fast.', 'response time range in milliseconds', 'number of requests') }}
{{ panel('runs', '6. Load tests compared', 'The 95th percentile of each load test. Lower is better.', 'load test run, with its number of users', '95th percentile in milliseconds') }}
<div class="scroll" id="runs-table"></div>
{{ panel('slow', '7. Slowest UI tests', 'Where to look first if the suite takes too long.', 'rank, 1 is slowest (names below)', 'seconds') }}
<ol id="slow-names"></ol>
</div>

</div>
<div data-pane="cover" hidden><p>Built from the code on every refresh. Green means a test or the Postman collection mentions the test ID or route. A control that a test finds by its text shows as not covered, and green does not prove the check is thorough.</p><div id="cover" data-testid="coverage"></div></div>
<div data-pane="code" hidden><h2>Every UI test</h2>
<div class="scroll" style="max-height:24rem;overflow:auto"><table data-testid="results"><tr><th>Test</th><th>Area</th><th>Seconds</th><th>Result</th></tr>{% for r in results %}<tr><td>{{ r.name }}</td><td>{{ r.file }}</td><td>{{ r.time }}</td><td class="{{ r.status }}">{{ r.status }}</td></tr>{% endfor %}</table></div>
<h2>Framework code</h2>
{% for f in files %}<details class="panel"><summary><code>{{ f.path }}</code></summary><div class="code"><pre style="max-height:22rem;overflow:auto">{{ f.text }}</pre></div></details>{% endfor %}
</div>
</div>
<script src="/static/js/quality.js?v=3"></script>
{% endblock %}
~~~~

### FILE: app/templates/soon.html

~~~~
{% extends "base.html" %}{% block content %}
<h1>Not built yet</h1><p>This page is coming in a later step.</p>
{% endblock %}
~~~~

### FILE: automation/config.py

~~~~
import os

BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:8000")
USERNAME = os.getenv("HRM_USER", "admin")
PASSWORD = os.getenv("HRM_PASSWORD", "admin123")
~~~~

### FILE: automation/conftest.py

~~~~
import subprocess, sys, time, urllib.request
from datetime import datetime
from pathlib import Path

import pytest
from playwright.sync_api import expect

from config import BASE_URL, PASSWORD, USERNAME
from pages.employee_page import EmployeePage
from pages.login_page import LoginPage
from utils.data import new_employee

ROOT = Path(__file__).parent
FAILURES = []


def is_up():
    try:
        urllib.request.urlopen(BASE_URL, timeout=2)
        return True
    except OSError:
        return False


@pytest.fixture(scope="session")
def base_url():
    """Uses a running server, or starts the local one for this run."""
    server = None
    if not is_up():
        if "127.0.0.1:8000" not in BASE_URL:
            pytest.exit(f"Cannot reach {BASE_URL}")
        server = subprocess.Popen([sys.executable, "-m", "uvicorn", "app.main:app"], cwd=ROOT.parent)
        for _ in range(40):
            if is_up():
                break
            time.sleep(0.5)
    yield BASE_URL
    if server:
        server.terminate()


@pytest.fixture(scope="session")
def auth_state(browser, base_url, tmp_path_factory):
    """Log in once and reuse the session in every test."""
    context = browser.new_context(base_url=base_url)
    page = context.new_page()
    LoginPage(page).open().login(USERNAME, PASSWORD)
    expect(page.get_by_test_id("page-title")).to_be_visible()  # wait for the session cookie
    path = tmp_path_factory.mktemp("auth") / "state.json"
    context.storage_state(path=path)
    context.close()
    return path


@pytest.fixture
def logged_in(new_context, auth_state):
    return new_context(storage_state=auth_state).new_page()


@pytest.fixture
def employee(logged_in):
    """A fresh employee for one test, removed afterwards."""
    page = EmployeePage(logged_in).open()
    data = new_employee()
    page.add(data)
    yield data
    page.open().delete_if_present(data["email"])


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    report = (yield).get_result()
    if report.failed:
        message = str(call.excinfo.value).strip().splitlines()[0]
        kind = "Planted defect" if item.get_closest_marker("bug") else "Needs investigation"
        FAILURES.append((item.name, kind, message.replace("|", "/")[:160]))


def pytest_sessionfinish(session):
    """A simple defect log, rewritten on each run."""
    (ROOT / "reports").mkdir(exist_ok=True)
    rows = [f"| {i} | {n} | {k} | {m} | Open |" for i, (n, k, m) in enumerate(FAILURES, 1)]
    (ROOT / "reports" / "defects.md").write_text("\n".join(
        [f"# Defect log, {datetime.now():%Y-%m-%d %H:%M}", "", "| # | Test | Type | Failure | Status |",
         "|---|---|---|---|---|", *rows]) + "\n", encoding="utf-8")
~~~~

### FILE: automation/pages/base_page.py

~~~~
class BasePage:
    PATH = "/"

    def __init__(self, page):
        self.page = page

    def open(self):
        self.page.goto(self.PATH)
        return self

    def by(self, test_id):
        return self.page.get_by_test_id(test_id)
~~~~

### FILE: automation/pages/employee_page.py

~~~~
from playwright.sync_api import expect

from pages.base_page import BasePage


class EmployeePage(BasePage):
    PATH = "/automation/employees"

    def row(self, email):
        return self.by("employee-row").filter(has_text=email)

    def fill(self, data):
        for field in ("first_name", "last_name", "email", "job_title"):
            self.by(f"emp-{field}").fill(data[field])
        self.by("emp-department").select_option(data["department"])

    def add(self, data):
        self.fill(data)
        self.by("emp-save").click()
        expect(self.by("message")).to_be_visible()  # the page updates without reloading

    def edit(self, email, **changes):
        self.row(email).get_by_role("link", name="Edit").click()
        expect(self.page.get_by_role("heading", name="Edit employee")).to_be_visible()
        for field, value in changes.items():
            self.by(f"emp-{field}").fill(value)
        self.by("emp-save").click()

    def delete(self, email):
        self.page.once("dialog", lambda d: d.accept())
        self.row(email).get_by_role("button", name="Delete").click()

    def delete_if_present(self, email):
        if self.row(email).count():
            self.delete(email)

    def search(self, text):
        self.by("search-input").fill(text)
        self.by("search-button").click()
~~~~

### FILE: automation/pages/leave_page.py

~~~~
from pages.base_page import BasePage


class LeavePage(BasePage):
    PATH = "/automation/leave"

    def request(self, start, end, reason):
        self.by("leave-start").fill(start)
        self.by("leave-end").fill(end)
        self.by("leave-reason").fill(reason)
        self.by("leave-submit").click()

    def row(self, reason):
        return self.by("leave-row").filter(has_text=reason)
~~~~

### FILE: automation/pages/login_page.py

~~~~
from pages.base_page import BasePage


class LoginPage(BasePage):
    PATH = "/login"

    def login(self, username, password):
        self.by("login-username").fill(username)
        self.by("login-password").fill(password)
        self.by("login-submit").click()
~~~~

### FILE: automation/tests/test_controls.py

~~~~
import re

import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.regression


def test_form_controls(logged_in, tmp_path):
    p = logged_in
    p.goto("/automation/forms")
    upload = tmp_path / "cv.txt"
    upload.write_text("sample")
    for test_id, value in [("text", "hello"), ("password", "pw"), ("number", "7"), ("date", "2027-01-01"),
                           ("textarea", "notes"), ("autosuggest", "Delhi"), ("slider", "80")]:
        p.get_by_test_id(test_id).fill(value)
    p.get_by_test_id("dropdown").select_option("India")
    p.get_by_test_id("multiselect").select_option(["Python", "SQL"])
    p.get_by_test_id("check-music").check()
    p.get_by_test_id("radio-2").check()
    p.get_by_test_id("upload").set_input_files(upload)
    expect(p.get_by_test_id("readonly")).not_to_be_editable()
    expect(p.get_by_test_id("disabled")).to_be_disabled()
    p.get_by_test_id("form-submit").click()
    for text in ["hello", "India", "Python", "Music", "Part time", "cv.txt"]:
        expect(p.get_by_test_id("form-result")).to_contain_text(text)
    p.get_by_test_id("form-reset").click()
    expect(p.get_by_test_id("text")).to_have_value("")


@pytest.mark.parametrize("button, expected", [("single", "Clicked"), ("double", "Double clicked"),
                                              ("context", "Right clicked")])
def test_clicks(logged_in, button, expected):
    logged_in.goto("/automation/actions")
    target = logged_in.get_by_test_id(f"btn-{button}")
    if button == "double":
        target.dblclick()
    else:
        target.click(button="right" if button == "context" else "left")
    expect(logged_in.get_by_test_id("action-result")).to_have_text(expected)


@pytest.mark.parametrize("button, accept, expected", [("alert", True, "Alert closed"),
    ("confirm", True, "Accepted"), ("confirm", False, "Dismissed"), ("prompt", True, "Prompt value: Asha")])
def test_dialogs(logged_in, button, accept, expected):
    logged_in.goto("/automation/actions")
    logged_in.once("dialog", lambda d: d.accept("Asha") if accept else d.dismiss())
    logged_in.get_by_test_id(f"btn-{button}").click()
    expect(logged_in.get_by_test_id("action-result")).to_have_text(expected)


def test_waits_window_download(logged_in):
    p = logged_in
    p.goto("/automation/actions")
    p.get_by_test_id("btn-delay").click()
    expect(p.get_by_test_id("delayed")).to_be_visible()
    p.get_by_test_id("btn-enable").click()
    expect(p.get_by_test_id("btn-target")).to_be_enabled()
    p.get_by_test_id("btn-toast").click()
    expect(p.get_by_test_id("toast")).to_be_visible()
    p.get_by_test_id("hover").hover()
    expect(p.get_by_test_id("tooltip")).to_be_visible()
    with p.expect_popup() as popup:
        p.get_by_test_id("new-tab").click()
    expect(popup.value).to_have_title(re.compile("HRM"))
    with p.expect_download() as download:
        p.get_by_test_id("download").click()
    assert download.value.suggested_filename == "sample.txt"


def test_widgets(logged_in):
    p = logged_in
    p.goto("/automation/widgets")
    p.get_by_test_id("modal-open").click()
    expect(p.get_by_test_id("modal")).to_be_visible()
    p.get_by_test_id("modal-close").click()
    p.get_by_test_id("tab-2").click()
    expect(p.get_by_test_id("tab-panel")).to_have_text("Job details")
    p.get_by_test_id("accordion").locator("summary").click()
    expect(p.get_by_text("Hidden policy text.")).to_be_visible()
    p.get_by_test_id("drag").drag_to(p.get_by_test_id("drop"))
    expect(p.get_by_test_id("drop")).to_have_text("Dropped!")
    p.get_by_test_id("add-item").click()
    expect(p.get_by_test_id("item-list").locator("li")).to_have_count(1)
    p.get_by_test_id("load").click()
    expect(p.get_by_test_id("load-result")).to_have_text("Data loaded")
    frame = p.frame_locator("[data-testid=iframe]")
    frame.get_by_test_id("frame-input").fill("in frame")
    frame.get_by_role("button").click()
    expect(frame.get_by_role("button")).to_have_text("Clicked")
    p.get_by_test_id("shadow-input").fill("in shadow")
    p.get_by_text("Row 30", exact=True).scroll_into_view_if_needed()
~~~~

### FILE: automation/tests/test_employees.py

~~~~
import pytest
from playwright.sync_api import expect

from pages.employee_page import EmployeePage
from utils.data import new_employee


@pytest.mark.smoke
def test_create(logged_in, employee):
    expect(EmployeePage(logged_in).row(employee["email"])).to_be_visible()


@pytest.mark.regression
def test_update(logged_in, employee):
    page = EmployeePage(logged_in)
    page.edit(employee["email"], job_title="Lead")
    expect(page.row(employee["email"])).to_contain_text("Lead")


@pytest.mark.smoke
def test_delete(logged_in, employee):
    page = EmployeePage(logged_in)
    page.delete(employee["email"])
    expect(page.row(employee["email"])).to_have_count(0)


@pytest.mark.regression
def test_search(logged_in, employee):
    page = EmployeePage(logged_in)
    page.search(employee["last_name"])
    expect(page.by("employee-row")).to_have_count(1)


@pytest.mark.regression
def test_duplicate_email_refused(logged_in, employee):
    page = EmployeePage(logged_in)
    page.add(new_employee(email=employee["email"]))
    expect(page.by("message")).to_have_text("Email already exists")


@pytest.mark.regression
def test_load_samples(logged_in):
    page = EmployeePage(logged_in).open()
    page.by("load-sample-employees").click()
    expect(page.by("message")).to_contain_text("sample employees added")
~~~~

### FILE: automation/tests/test_leave.py

~~~~
import uuid

import pytest
from playwright.sync_api import expect

from pages.leave_page import LeavePage


@pytest.mark.regression
@pytest.mark.parametrize("button, status", [("Approve", "approved"), ("Reject", "rejected")])
def test_leave_decision(logged_in, employee, button, status):
    page = LeavePage(logged_in).open()
    reason = uuid.uuid4().hex
    page.by("leave-employee").select_option(label=f"{employee['first_name']} {employee['last_name']}")
    page.request("2027-02-01", "2027-02-02", reason)
    page.row(reason).get_by_role("button", name=button).click()
    expect(page.row(reason)).to_contain_text(status)


@pytest.mark.regression
def test_end_before_start(logged_in, employee):
    page = LeavePage(logged_in).open()
    page.request("2027-02-05", "2027-02-01", "bad dates")
    expect(page.by("message")).to_have_text("End date is before start date")
~~~~

### FILE: automation/tests/test_login.py

~~~~
import pytest
from playwright.sync_api import expect

from config import PASSWORD, USERNAME
from pages.login_page import LoginPage


@pytest.mark.smoke
def test_valid_login_then_logout(page):
    LoginPage(page).open().login(USERNAME, PASSWORD)
    expect(page.get_by_test_id("page-title")).to_have_text("Employees")
    page.goto("/")
    expect(page.get_by_test_id("home-logout")).to_be_visible()
    page.get_by_test_id("nav-logout").click()
    expect(page.get_by_test_id("nav-login")).to_be_visible()


@pytest.mark.regression
def test_wrong_password(page):
    LoginPage(page).open().login(USERNAME, "wrong")
    expect(page.get_by_test_id("login-error")).to_be_visible()


@pytest.mark.regression
def test_protected_page_needs_login(page):
    page.goto("/automation/employees")
    expect(page.get_by_test_id("login-submit")).to_be_visible()
~~~~

### FILE: automation/tests/test_planted_bugs.py

~~~~
"""Each test states the correct requirement, so it fails while the defect exists."""
import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.bug


@pytest.fixture
def bugs(logged_in):
    logged_in.goto("/automation/bugs")
    return logged_in


def test_bug01_total(bugs):
    expect(bugs.get_by_test_id("bug-total")).to_have_text("200", timeout=2000)


def test_bug02_counter(bugs):
    bugs.get_by_test_id("bug-count-btn").click()
    expect(bugs.get_by_test_id("bug-count")).to_have_text("1", timeout=2000)


def test_bug03_email(bugs):
    bugs.get_by_test_id("bug-email").fill("not-an-email")
    bugs.get_by_test_id("bug-email-btn").click()
    expect(bugs.get_by_test_id("bug-email-msg")).not_to_have_text("Subscribed", timeout=2000)


def test_bug04_select_all(bugs):
    bugs.get_by_test_id("bug-all").check()
    expect(bugs.get_by_test_id("bug-item-3")).to_be_checked(timeout=2000)


def test_bug05_spelling(bugs):
    expect(bugs.get_by_test_id("bug-label")).to_have_text("Submit", timeout=2000)


def test_bug06_password_hidden(bugs):
    expect(bugs.get_by_test_id("bug-password")).to_have_attribute("type", "password", timeout=2000)


def test_bug07_sort(bugs):
    bugs.get_by_test_id("bug-sort-btn").click()
    expect(bugs.get_by_test_id("bug-list").locator("li")).to_have_text(["9", "25", "100"], timeout=2000)


def test_bug08_save(bugs):
    bugs.get_by_test_id("bug-save").click()
    expect(bugs.get_by_test_id("bug-save-msg")).to_have_text("Saved", timeout=2000)
~~~~

### FILE: automation/utils/data.py

~~~~
import uuid


def new_employee(**changes):
    tag = uuid.uuid4().hex[:8]
    return {"first_name": "Auto", "last_name": tag, "email": f"auto.{tag}@test.local",
            "department": "QA", "job_title": "Tester", **changes}
~~~~

### FILE: .github/workflows/ui-tests.yml

~~~~
name: UI tests
on: [push, pull_request]
jobs:
  ui:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: {python-version: "3.12"}
      - run: pip install -r requirements.txt -r automation/requirements.txt
      - run: playwright install --with-deps chromium
      - run: pytest -c automation/pytest.ini --rootdir automation automation/tests -m "not bug"
      - uses: actions/upload-artifact@v4
        if: always()
        with: {name: reports, path: "**/reports"}
~~~~

### FILE: api_automation/pytest.ini

~~~~
[pytest]
pythonpath = .
testpaths = tests
~~~~

### FILE: api_automation/run.ps1

~~~~
# Runs all API tests. Start the app first.
Set-Location (Split-Path $PSScriptRoot)
$py = ".\.venv\Scripts\python.exe"
& $py -m pytest -c api_automation\pytest.ini --rootdir api_automation api_automation\tests --html=api_automation\reports\all.html --self-contained-html
Invoke-Item api_automation\reports\all.html
~~~~

### FILE: automation/pytest.ini

~~~~
[pytest]
pythonpath = .
testpaths = tests
addopts = --html=reports/report.html --self-contained-html --junitxml=reports/junit.xml --screenshot=only-on-failure --tracing=retain-on-failure --output=reports/artifacts
markers =
    smoke: critical paths
    regression: full functional checks
    bug: planted defects that are expected to fail
~~~~

### FILE: automation/run.ps1

~~~~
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
~~~~
