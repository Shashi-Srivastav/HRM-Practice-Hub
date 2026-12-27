# HRM Practice Hub

<<<<<<< HEAD
A practice HR app (FastAPI) with a UI automation framework (Python, pytest, Playwright, Page Object Model).
Full project details: [documentation](docs/HRM_Practice_Hub_Documentation.md). Framework rules: [automation/FRAMEWORK.md](automation/FRAMEWORK.md).
=======
Version 11, 27 December 2026. This one file describes the idea, design, behaviour, history and full source of the project.
>>>>>>> 3aa086c (update v12)

## 1. Run the tests

<<<<<<< HEAD
From the project folder, in PowerShell:
=======
1. Treat this file as the source of truth. `docs/BLUEPRINT.md` and `README.md` in the project are older.
2. The owner is a fresher building a portfolio for test automation job interviews. Explain simply.
3. Keep the stack, folder structure, names, design tokens and `data-testid` values unless the owner asks to change them.
4. The owner does not want manual editing. With every change, give a ready-to-paste **PowerShell** script that applies it to the project folder and prints whether it worked.
5. Give complete files or exact replacements. Say what was tested and what was not.
6. The owner's project folder is `<your project folder>` (Windows, VS Code, Python 3.14).
7. Never ask for or print the real API key. `.env` and `*.db` stay out of Git.
8. Section 12 holds every source file. After changing code, update this document too.

## Contents
1. Idea and goals · 2. Requests so far · 3. Architecture · 4. Design system · 5. Pages and behaviour · 6. Data · 7. API reference · 8. AI section · 9. Security · 10. Testing and status · 11. Run, rebuild and extend · 12. Source code

## 1. Idea and goals

**Abstract.** HRM Practice Hub is a small web app, inspired by OrangeHRM but with its own design, that is built to be tested. It puts three skills in one demonstrable project: UI automation, API testing and AI-assisted testing.

**Problem.** A fresher needs something concrete to show in an interview, and a stable target to practise on.

**Approach.** One FastAPI application with server-rendered pages, stable test IDs, fake data, an isolated API database and a human-reviewed AI helper.

**Honest interview line.** "It is a practice app I built with AI help. The AI page drafts test cases and analyses failures, and I review the output."

```mermaid
mindmap
  root((HRM Practice Hub))
    UI automation
      Employees
      Leave
      Controls and widgets
    API testing
      CRUD
      Auth
      Postman assertions
    AI assisted
      Test cases
      Failure analysis
```

Version 9: favicon `app/static/favicon.svg`; longer API guide; lab tokens are signed and need no storage; Vercel support (entry `app/main.py`, databases in `/tmp` so data is temporary, AI switched off when `VERCEL` is set, `SECRET_KEY` set as a Vercel environment variable).

Version 10: login lasts 30 days across restarts (key kept in `.secret_key`), header Log out link, 10 wrong passwords per minute limit, security headers. New hub section `/automation/bugs` with 8 deliberate UI defects, and deliberate API defects under `/api/lab/buggy`. Never fix these unless asked.

Version 11: header, home and footer switch between Log in and Log out; AI page has its own guide; UI automation framework version 1 in `automation/` (Python, pytest, Playwright, Page Object Model, HTML and JUnit reports, traces, defect log, CI in `.github/workflows/ui-tests.yml`). See `automation/FRAMEWORK.md`.

## 2. What the owner asked for, and what was done

| # | Request | Result |
|---|---|---|
| 1 | Build the website from a blueprint | Login, layout, database, auth API |
| 2 | Fix a broken virtual environment | Recreate `.venv`, use `python -m` |
| 3 | A full OrangeHRM-like UI automation area | Five-section hub with employees, leave and controls |
| 4 | Apply changes to the local project without manual work | PowerShell `Expand-Archive` commands |
| 5 | Add AI automation to the header | Test case generator and failure analyzer |
| 6 | Explain it for interviews | Plain explanation and honest talking points |
| 7 | Protect the API key and bill, format AI output | Server limits, Markdown rendering |
| 8 | Best, consistent, modern design | New design system with light and dark themes (owner loved it) |
| 9 | A big-company style footer and a Postman API section | Multi-column footer, API lab with its own database and collection |
| 10 | This documentation | This file |

```mermaid
timeline
  title Build history
  Blueprint : Scope and stack chosen
  v1 : Login and layout
  UI update : Automation hub
  AI update : AI tools
  Secure update : Rate limits
  v3 : Design system
  v4 : Footer and API lab
```

## 3. Architecture

Stack: Python, FastAPI, SQLAlchemy, SQLite, Jinja2, plain CSS and JavaScript, Starlette session cookie, Google Gemini over REST. No front-end build step.

```mermaid
flowchart LR
  B[Browser or Playwright] --> P[pages.py and ai.py]
  M[Postman] --> L[lab.py /api/lab]
  M --> A[auth.py /api/auth]
  P --> H[(hrm.db)]
  A --> H
  L --> T[(api_lab.db)]
  P --> J[Jinja templates]
  P --> G[Gemini API, AI page only]
```

```mermaid
sequenceDiagram
  User->>Server: POST /login
  Server->>Database: find user, check PBKDF2 hash
  Server-->>User: session cookie, redirect to /automation/employees
```

## 4. Design system

Direction: calm, product-grade interface. Soft indigo glow at the top, white cards, violet gradient actions, a sticky blurred header and a multi-column footer. All styles live in `app/static/css/app.css`.

| Token | Light | Dark | Used for |
|---|---|---|---|
| `--bg` | #f7f8fc | #0f1120 | page background, inputs |
| `--card` | #ffffff | #181b2e | cards, header, footer |
| `--ink` | #171a2b | #eceefa | main text |
| `--muted` | #5d637e | #a3a8c4 | secondary text |
| `--line` | #e3e5f0 | #2b2f49 | borders |
| `--brand` | #5146e5 | #7c72ff | links, gradient start, focus |
| `--brand2` | #8b3ff0 | #a866ff | gradient end |
| `--soft` | #efeefd | #26254a | active menu, pills, table head |
| `--code` | #282c34 | #0a0c16 | code blocks |

- **Type:** Plus Jakarta Sans 400 to 800 (Segoe UI fallback), body 15.5px/1.65; JetBrains Mono for code. h1 is `clamp(1.9rem,4.5vw,3rem)`.
- **Shape:** cards 18px radius, inputs and buttons 12px, table 14px, pills and header links fully round.
- **Width:** content max 72rem, centred.
- **Motion:** cards that are links lift 3px on hover; reduced-motion preference is respected.
- **Theme:** follows the operating system (`prefers-color-scheme`); there is no toggle.
- **Season effects:** a custom header menu (`.theme`, test IDs `theme-select`, `theme-christmas`, `theme-winter`, `theme-summer`, `theme-auto`, `theme-off`) drives `app/static/js/themes.js`. Effects are light and drawn on a canvas with `pointer-events: none`. Christmas: falling snow piles at the bottom; sweeping the mouse along the bottom rolls it into a ball; double-clicking a ball removes it. Winter: six-armed stellar dendrite crystals. Summer: a half sun cut off at the top right, faint glow and a few particles. Auto picks by month and is off under browser automation. There is no snowman.
- **Responsive:** below 46rem the hub menu stacks above content, header stops being sticky, footer becomes two columns.

### Header
Gradient "HRM Hub" wordmark on the left, then Home, UI Automation, API Testing, AI Automation, Documentation, Coming Soon. The current page is a soft violet pill.

### Footer
Five columns: brand and one-line purpose (double width), Practice, API, Learn, Account. A bottom bar holds "© 2026 HRM Practice Hub. Sample data only." and "Back to top".

### Wireframes
```text
+--------------------------------------------------------------+
| HRM Hub        Home  UI  API  AI  Coming Soon       |  sticky header
+--------------------------------------------------------------+
|  +-----------+  +------------------------------------------+ |
|  | Employees |  | Page title            [status message]   | |  UI hub
|  | Leave     |  | search row                               | |
|  | Forms     |  | add/edit form grid                       | |
|  | Clicks    |  | table                                    | |
|  | Widgets   |  |                                          | |
|  | Log out   |  |                                          | |
|  +-----------+  +------------------------------------------+ |
+--------------------------------------------------------------+
| Brand      | Practice | API | Learn | Account                |  footer
+--------------------------------------------------------------+

Home:  centred hero -> three cards (UI, API, AI)
AI:    title + calls-left pill -> two form cards -> answer card
API:   centred hero + download -> two info cards -> endpoint table
```

## 5. Pages and behaviour

| Route | Login | What happens |
|---|---|---|
| `/` | no | Hero, demo account `admin` / `admin123`, three cards |
| `/login` | no | Wrong details show an error with status 401 |
| `/logout` | no | Clears session, goes to login |
| `/dashboard`, `/automation`, `/employees` | yes | Redirect to the employees section |
| `/automation/employees` | yes | Search, add, edit (`?edit=id`), delete with confirm, sort by name; duplicate email is refused |
| `/automation/leave` | yes | Request, approve, reject; end date cannot precede start |
| `/automation/forms` | yes | All input types; submit prints JSON on the page, nothing is uploaded |
| `/automation/actions` | yes | Click, double, right click, alert, confirm, prompt, 3s delayed and enabled buttons, toast, window, tab, hover, download |
| `/automation/widgets` | yes | Modal, tabs, accordion, drag and drop, dynamic list, 3s loading, iframe, shadow DOM, scroll box |
| `/ai` | yes | Two AI tools, copy button on code |
| `/api-testing` | no | Endpoint guide and collection download |
| `/future` | no | "Not built yet" |
| `/docs`, `/redoc` | no | Generated API documentation |

Version 5: the HRM App header link is removed. Employees and Leave have a "Load sample" button (6 employees, 5 leave requests, duplicates skipped). The add form has an optional custom department. The footer credits the owner and Claude, with GitHub and build-chat links read from `app/site.json` (keys name, github, chat).

Version 6: owner is Shashi Srivastava (https://github.com/Shashi-Srivastav). The footer has one bottom bar. `/documentation` shows this file on the site, README.md is this file, and the API Testing page has step-by-step Postman help.

## 6. Data

```mermaid
erDiagram
  EMPLOYEES ||--o{ LEAVE_REQUESTS : has
  USERS { int id string username string password_hash string role }
  EMPLOYEES { int id string first_name string last_name string email string department string job_title }
  LEAVE_REQUESTS { int id int employee_id date start_date date end_date string reason string status }
  AI_CALLS { int id float at }
  STAFF { int id string first_name string last_name string email string department int salary }
```

`hrm.db` holds users, employees (5 seeded), leave requests and AI call times. `api_lab.db` holds only `staff` (6 seeded). Both are created automatically. Deleting an employee also deletes their leave.

## 7. API reference

Lab base: `http://127.0.0.1:8000/api/lab`. Get a token with `POST /token` and body `{"username":"lab","password":"lab123"}`. Writes need `Authorization: Bearer <token>` or `X-API-Key: lab-key-123`. Reads are public. These are practice credentials.

| Method | Path | Success | Errors |
|---|---|---|---|
| POST | `/token` | 200 | 401, 422 |
| GET | `/employees` | 200 | 422 |
| GET | `/employees/{id}` | 200 | 404 |
| POST | `/employees` | 201 + Location | 401, 409, 422 |
| PUT | `/employees/{id}` | 200 | 401, 404, 409, 422 |
| PATCH | `/employees/{id}` | 200 | 400, 401, 404, 409, 422 |
| DELETE | `/employees/{id}` | 204 | 401, 404 |
| POST | `/reset` | 200 | 401 |

List parameters: `search`, `department`, `sort` (id, first_name, salary), `order` (asc, desc), `page` (from 1), `limit` (1 to 50). The total is in the body and in `X-Total-Count`. Body fields: first_name, last_name, email, department (QA, IT, HR, Sales, Finance), salary (0 to 10000000). Unknown fields are rejected.

Separate HRM auth: `POST /api/auth/login` and `POST /api/auth/logout` (204), using the HRM user.

The Postman collection has 12 ordered requests: token, reset, filtered list, create, duplicate, get, PUT, PATCH, invalid, no auth, delete, get deleted. Running it resets lab data.

## 8. AI section

Model `gemini-3.5-flash-lite` (override with `GEMINI_MODEL` in `.env`). Key: `GEMINI_API_KEY` in `.env`. Output is a draft for a person to check; the app does not run generated scripts. Without a key, a message says so and no call is made.

```mermaid
flowchart TD
  S[Submit] --> V{Logged in, token valid, 1-2000 chars?}
  V -- no --> R[Redirect]
  V -- yes --> K{Key set?}
  K -- no --> N[Explain how to add it]
  K -- yes --> C{Cached?}
  C -- yes --> D[Show saved answer]
  C -- no --> L{Free lock, under 20 per 24h, 15s gap?}
  L -- no --> W[Show reason]
  L -- yes --> G[Record call, ask Gemini] --> H[Escape, then format Markdown]
```

## 9. Security and limits

- Passwords are salted PBKDF2 hashes. Session cookie is `SameSite=strict`.
- The AI form has a page token. Limits are enforced on the server and survive restarts.
- AI output and input are HTML-escaped before formatting.
- The app limits cannot protect a leaked key; keep billing off for practice.
- Not production ready: demo passwords, in-memory API tokens and cache, no login rate limit, HRM forms rely on the SameSite cookie, the app assumes one server process.
- A random session secret is made at each start unless the `SECRET_KEY` environment variable is set, so a restart or reload logs you out. The app does not load `SECRET_KEY` from `.env`.

## 10. Testing and status

| Area | Checked | Not checked |
|---|---|---|
| Pages, login, employee and leave actions | automated requests | manual browser clicks of every widget |
| AI limits and formatting | fake AI reply | a real Gemini call by the assistant |
| API lab | Newman: 12 requests, 29 assertions, 0 failures | Postman desktop app |
| Design | owner liked v3 | assistant has not viewed it in a browser |

**Not built yet (roadmap, from the blueprint):** Playwright UI tests with Page Object Model, pytest API tests, GitHub Actions, README screenshots, online deployment, Coming Soon content, HRM employee and leave REST API. Building the Playwright tests is the most useful next step for interviews.

## 11. Run, rebuild and extend
>>>>>>> 3aa086c (update v12)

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

<<<<<<< HEAD
Each run replaces the previous reports.

Watch one test slowly:

```powershell
cd automation
.\.venv\Scripts\python.exe -m pytest -k test_create --headed --slowmo 800
=======
```mermaid
pie showData
  "Python" : 1123
  "HTML" : 349
  "JSON" : 377
  "CSS" : 77
  "JavaScript" : 178
>>>>>>> 3aa086c (update v12)
```

Replay a failure step by step (use the path of a `trace.zip` inside `reports\artifacts`):

```powershell
.\.venv\Scripts\python.exe -m playwright show-trace <path to trace.zip>
```

<<<<<<< HEAD
## 3. How it works
=======
`accordion`, `action-result`, `add-item`, `ai-left`, `ai-result`, `ai-source`, `ai-title`, `ai-{{ id }}-input`, `ai-{{ id }}-run`, `api-title`, `autosuggest`, `btn-target`, `btn-{{ id }}`, `bug-all`, `bug-count`, `bug-count-btn`, `bug-email`, `bug-email-btn`, `bug-email-msg`, `bug-item-{{ i }}`, `bug-label`, `bug-list`, `bug-password`, `bug-save`, `bug-save-msg`, `bug-sort-btn`, `bug-total`, `check-{{ c|lower }}`, `credits`, `date`, `delayed`, `delete-{{ e.id }}`, `disabled`, `docs-title`, `download`, `download-collection`, `download-docs`, `drag`, `drop`, `dropdown`, `edit-{{ e.id }}`, `emp-custom-department`, `emp-department`, `emp-save`, `emp-{{ f }}`, `employee-row`, `employee-table`, `form-reset`, `form-result`, `form-submit`, `home-login`, `home-logout`, `home-open`, `hover`, `iframe`, `item-list`, `leave-employee`, `leave-end`, `leave-reason`, `leave-row`, `leave-start`, `leave-submit`, `leave-table`, `load`, `load-result`, `load-sample-employees`, `load-sample-leave`, `login-error`, `login-password`, `login-submit`, `login-username`, `logout`, `menu-{{ key }}`, `message`, `modal`, `modal-close`, `modal-open`, `multiselect`, `nav-login`, `nav-logout`, `nav-{{ id }}`, `new-tab`, `number`, `owner-github`, `page-title`, `password`, `radio-{{ loop.index }}`, `readonly`, `remove-item`, `scroll-box`, `search-button`, `search-input`, `search-reset`, `shadow-host`, `shadow-input`, `slider`, `sort-name`, `status-{{ l.id }}`, `tab-1`, `tab-2`, `tab-panel`, `text`, `textarea`, `theme-auto`, `theme-christmas`, `theme-off`, `theme-select`, `theme-summer`, `theme-winter`, `tooltip`, `upload`, `{{ s }}-{{ l.id }}`
>>>>>>> 3aa086c (update v12)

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

<<<<<<< HEAD
```powershell
git add .
git commit -m "Add UI automation framework"
git push
```
=======
~~~~
.venv/
__pycache__/
*.db
.env
.secret_key
reports/
~~~~
>>>>>>> 3aa086c (update v12)

If there is no GitHub repository yet, create an empty one on github.com first, then:

<<<<<<< HEAD
```powershell
git branch -M main
git remote add origin https://github.com/Shashi-Srivastav/hrm-practice-hub.git
git push -u origin main
```
=======
~~~~
.venv/
.env
*.db
__pycache__/
.secret_key
reports/
automation/
~~~~
>>>>>>> 3aa086c (update v12)

Open the repository's **Actions** tab, click the run, and download **reports** at the bottom.

## 5. Deploy

The framework is not hosted: it runs on your computer or in GitHub Actions. To publish the app:

```powershell
npx vercel@latest --prod
```

To test the published site, set the address and run again. Its data is temporary, so some tests may fail there:

<<<<<<< HEAD
```powershell
$env:BASE_URL = "https://your-app.vercel.app"
powershell -ExecutionPolicy Bypass -File .\automation\run.ps1 smoke
Remove-Item Env:BASE_URL
```

## 6. Versions and contributing

Every version is on the [Releases](../../releases) page; see the [changelog](CHANGELOG.md). Issues and pull requests are welcome: read [CONTRIBUTING.md](CONTRIBUTING.md). Licensed under [MIT](LICENSE).
=======
~~~~
import os
import secrets
from fastapi import FastAPI
from pathlib import Path
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from .routers import ai, auth, lab, pages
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
app.include_router(auth.router)
app.include_router(pages.router)
app.include_router(ai.router)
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

### FILE: app/routers/pages.py

~~~~
import json
import time
from datetime import date
from pathlib import Path
from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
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


@router.get("/future")
def soon(request: Request):
    return page(request, "soon.html")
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
    token = request.session.setdefault("csrf", secrets.token_hex(16))
    return page(request, "ai.html", csrf=token, left=max(DAILY_LIMIT - len(usage()), 0),
                limit=DAILY_LIMIT, max_input=MAX_INPUT, **data)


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


def reset_data():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        db.add_all(Staff(first_name=f, last_name=l, department=d, salary=s,
                         email=f"{f.lower()}@lab.test") for f, l, d, s in SEED)
        db.commit()


Base.metadata.create_all(engine)
with Session(engine) as _db:
    empty = not _db.scalar(select(func.count(Staff.id)))
if empty:
    reset_data()


def db_session():
    with Session(engine) as db:
        yield db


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
  <link rel="stylesheet" href="/static/css/app.css?v=8">
</head>
<body>
  <nav>
    <b class="brand">HRM Hub</b>
    {% set path = request.url.path %}
    {% for url, id, label, match in [('/','home','Home','/'), ('/automation','automation','UI Automation','/automation'), ('/api-testing','api','API Testing','/api-testing'), ('/ai','ai','AI Automation','/ai'), ('/documentation','docs','Documentation','/documentation'), ('/future','future','Coming Soon','/future')] %}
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
        ('Account', [('Log out','/logout') if request.session.user else ('Log in','/login'),('Coming soon','/future')])] %}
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
  <div id="season-hint" hidden>Sweep along the bottom to roll a snowball. Double-click it to remove.</div>
  <script src="/static/js/themes.js?v=2"></script>
</body>
</html>
~~~~

### FILE: app/templates/home.html

~~~~
{% extends "base.html" %}{% block content %}
<div class="hero"><h1>A practice HR app, built to be tested</h1>
<p>UI automation, API testing and AI-assisted testing in one project.</p>
{% if request.session.user %}<a class="button" href="/automation/employees" data-testid="home-open">Open the app</a> <a class="button" href="/logout" data-testid="home-logout">Log out</a>
<p>Signed in as <strong>{{ request.session.user }}</strong></p>{% else %}<a class="button" href="/login" data-testid="home-login">Log in</a>
<p>Demo account: <code>admin</code> / <code>admin123</code></p>{% endif %}</div>
<div class="cards">
  <a class="card" href="/automation"><h2>UI automation</h2><p>Forms, tables, popups, frames and drag and drop.</p></a>
  <a class="card" href="/api-testing"><h2>API testing</h2><p>CRUD, auth and Postman assertions.</p></a>
  <a class="card" href="/ai"><h2>AI automation</h2><p>Draft test cases and investigate failures.</p></a>
</div>
{% endblock %}
~~~~

### FILE: app/templates/login.html

~~~~
{% extends "base.html" %}{% block content %}
<h1>Log in</h1>
{% if error %}<p class="error" role="alert" data-testid="login-error">{{ error }}</p>{% endif %}
<form method="post" action="/login">
  <label>Username <input name="username" required data-testid="login-username"></label>
  <label>Password <input name="password" type="password" required data-testid="login-password"></label>
  <button data-testid="login-submit">Log in</button>
</form>
{% endblock %}
~~~~

### FILE: app/templates/soon.html

~~~~
{% extends "base.html" %}{% block content %}
<h1>Not built yet</h1><p>This page is coming in a later step.</p>
{% endblock %}
~~~~

### FILE: app/templates/hub.html

~~~~
{% extends "base.html" %}{% block content %}
<link rel="stylesheet" href="/static/css/hub.css">
<div class="hub">
<aside>
  {% for key, label in sections.items() %}<a href="/automation/{{ key }}" data-testid="menu-{{ key }}" class="{{ 'on' if key == section }}">{{ label }}</a>{% endfor %}
  <a href="/logout" data-testid="logout">Log out</a>
</aside>
<section>
<h1 data-testid="page-title">{{ sections[section] }}</h1>
{% if msg %}<p class="msg" role="status" data-testid="message">{{ msg }}</p>{% endif %}

{% if section == "employees" %}
<form class="row"><input name="q" value="{{ q }}" placeholder="Name or department" data-testid="search-input"><button data-testid="search-button">Search</button><a href="/automation/employees" data-testid="search-reset">Reset</a></form>
<form method="post" action="/automation/employees/sample"><button data-testid="load-sample-employees">Load sample employees</button></form>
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
  <td class="row"><a href="?edit={{ e.id }}" data-testid="edit-{{ e.id }}">Edit</a><form method="post" action="/automation/employees/{{ e.id }}/delete" onsubmit="return confirm('Delete this employee?')"><button data-testid="delete-{{ e.id }}">Delete</button></form></td></tr>
  {% else %}<tr><td colspan="5">No employees found.</td></tr>{% endfor %}</tbody>
</table></div>

{% elif section == "leave" %}
<form method="post" action="/automation/leave/sample"><button data-testid="load-sample-leave">Load sample leave requests</button></form>
<form method="post" action="/automation/leave" class="grid" style="margin-top:1rem">
  <label>Employee<select name="employee_id" required data-testid="leave-employee">{% for id, n in names.items() %}<option value="{{ id }}">{{ n }}</option>{% endfor %}</select></label>
  <label>Start date<input type="date" name="start_date" required data-testid="leave-start"></label>
  <label>End date<input type="date" name="end_date" required data-testid="leave-end"></label>
  <label>Reason<textarea name="reason" required data-testid="leave-reason"></textarea></label>
  <button data-testid="leave-submit">Request leave</button>
</form>
<div class="scroll"><table data-testid="leave-table"><tr><th>Employee</th><th>Dates</th><th>Reason</th><th>Status</th><th>Actions</th></tr>
{% for l in leaves %}<tr data-testid="leave-row"><td>{{ names.get(l.employee_id) }}</td><td>{{ l.start_date }} to {{ l.end_date }}</td><td>{{ l.reason }}</td><td data-testid="status-{{ l.id }}">{{ l.status }}</td><td class="row">{% for s, t in [('approved','Approve'),('rejected','Reject')] %}<form method="post" action="/automation/leave/{{ l.id }}/{{ s }}"><button data-testid="{{ s }}-{{ l.id }}">{{ t }}</button></form>{% endfor %}</td></tr>{% endfor %}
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
</section></div>
<script src="/static/js/hub.js?v=2"></script>
{% endblock %}
~~~~

### FILE: app/templates/ai.html

~~~~
{% extends "base.html" %}{% block content %}
<h1 data-testid="ai-title">AI Automation</h1>
<p>AI writes the first draft. You check it. <span class="pill" data-testid="ai-left">{{ left }} of {{ limit }} calls left today</span></p>
<div class="cards">
{% for id, title, label, hint in [
 ('tests', 'Generate test cases', 'Requirement', 'A user logs in with a username and password…'),
 ('failure', 'Analyze a failed test', 'Error log', 'TimeoutError: locator not found…')] %}
<form method="post" action="/ai" class="card ai">
  <h2>{{ title }}</h2>
  <input type="hidden" name="tool" value="{{ id }}"><input type="hidden" name="csrf" value="{{ csrf }}">
  <label>{{ label }}<textarea name="text" rows="5" required maxlength="{{ max_input }}" placeholder="{{ hint }}" data-testid="ai-{{ id }}-input">{{ text if tool == id }}</textarea></label>
  <button data-testid="ai-{{ id }}-run">{{ title }}</button>
</form>
{% endfor %}
</div>
{% if result %}<article class="card answer"><span class="pill" data-testid="ai-source">{{ source }}</span><div data-testid="ai-result">{{ result|safe }}</div></article>{% endif %}
<h2>About this section</h2>
{% for title, items in [
 ('What it is', ['Two assistants for a tester: a test case generator and a failure analyzer.']),
 ('Problem it solves', ['Writing first-draft test cases is slow.', 'Error logs take time to read, especially when you are new.']),
 ('How it works', ['Your browser sends the text to the Python server.', 'The server checks login, page token and limits, adds instructions and calls Google Gemini.', 'The reply is escaped, formatted and shown. The key stays on the server.', 'Code: app/routers/ai.py and app/templates/ai.html.']),
 ('How to use it', ['Write one requirement with its expected result, then Generate.', 'Or paste the error message with the failing line, then Analyze.', 'Check every case, replace TODO selectors and run the script yourself.']),
 ('Limits', ['20 calls in 24 hours, 15 seconds apart, one at a time.', 'Up to 2,000 characters. Repeating an input reuses the saved answer until restart.', 'AI is switched off on the public Vercel site.']),
 ('Warnings', ['AI can be wrong or invent selectors.', 'Never paste passwords, keys, personal or company data.', 'Never commit .env. Change the key if it is ever exposed.', 'App limits cannot protect a leaked key. Keep billing off for practice.']),
 ('Do not', ['Do not script repeated requests or share your login.', 'Do not present AI output as your own checked work before checking it.'])] %}
<details class="card" style="margin:.5rem 0;padding:1rem 1.25rem" {{ 'open' if loop.first }}><summary><strong>{{ title }}</strong></summary><ul>{% for i in items %}<li>{{ i }}</li>{% endfor %}</ul></details>
{% endfor %}
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/atom-one-dark.min.css">
<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>
<script>
window.hljs?.highlightAll();
let busy = false;
document.querySelectorAll('form.ai').forEach(f => f.addEventListener('submit', e => {
  if (busy) return e.preventDefault();
  busy = true;
  document.querySelectorAll('form.ai button').forEach(b => b.disabled = true);
  f.querySelector('button').textContent = 'Working…';
}));
addEventListener('pageshow', e => e.persisted && location.replace('/ai'));
document.querySelectorAll('.copy').forEach(b => b.onclick = async () => {
  await navigator.clipboard.writeText(b.closest('.code').querySelector('pre').textContent);
  b.textContent = 'Copied';
});
</script>
{% endblock %}
~~~~

### FILE: app/templates/api.html

~~~~
{% extends "base.html" %}{% block content %}
<div class="hero"><h1 data-testid="api-title">API testing lab</h1>
<p>Full CRUD on a separate database, ready for Postman.</p>
<a class="button" href="/static/postman/hrm-api-lab.json" download data-testid="download-collection">Download Postman collection</a></div>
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
<script>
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
</script>
{% endblock %}
~~~~

### FILE: app/site.json

~~~~
{
  "name": "Shashi Srivastava",
  "github": "https://github.com/Shashi-Srivastav",
  "chat": ""
}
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
~~~~

### FILE: app/static/css/hub.css

~~~~
/* styles moved to app.css */
~~~~

### FILE: app/static/js/hub.js

~~~~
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
  let W, H, theme, choice, bits = [], pile = [], balls = [], t = 0;

  const read = () => { try { return localStorage.getItem('season'); } catch { return null; } };
  const auto = () => {
    if (navigator.webdriver) return 'off'; // keeps automated test runs clean
    const m = new Date().getMonth();
    return m === 11 ? 'christmas' : m < 2 ? 'winter' : m >= 3 && m <= 5 ? 'summer' : 'off';
  };
  const rand = (a, b) => a + Math.random() * (b - a);
  const make = anywhere => ({ x: rand(0, W), y: anywhere ? rand(0, H) : -20, r: rand(1.5, 3), s: rand(.4, 1), a: rand(0, 6) });

  function start() {
    theme = choice === 'auto' ? auto() : choice;
    W = canvas.width = innerWidth; H = canvas.height = innerHeight;
    const count = { christmas: 60, winter: 28, summer: 14 }[theme] || 0;
    bits = Array.from({ length: Math.round(Math.min(count, W / 14)) }, () => make(true));
    pile = new Array(Math.ceil(W / 8) + 1).fill(0);
    balls = [];
    hint.hidden = theme !== 'christmas';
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
      const i = Math.max(0, Math.min(pile.length - 1, Math.round(p.x / 8)));
      if (theme === 'christmas' && p.y > H - pile[i]) {
        if (pile[i] < 28) for (let d = -2; d <= 2; d++) if (pile[i + d] !== undefined) pile[i + d] += (3 - Math.abs(d)) * .3;
        Object.assign(p, make(false));
      }
      if (p.y < -25 || p.y > H + 20) Object.assign(p, make(false), theme === 'summer' ? { y: H } : {});
      if (theme === 'christmas') circle(p.x, p.y, p.r, '#fff', '#9db8e0');
      else if (theme === 'winter') crystal(p);
      else circle(p.x, p.y, p.r, 'rgba(255,170,40,.35)');
    }
    if (theme === 'christmas') {
      c.beginPath(); c.moveTo(0, H);
      pile.forEach((h, i) => c.lineTo(i * 8, H - h));
      c.lineTo(W, H); c.fillStyle = '#fff'; c.fill(); c.strokeStyle = '#9db8e0'; c.stroke();
      for (const b of balls) circle(b.x, H - b.r, b.r, '#fff', '#8fb0d8');
    }
    if (theme === 'summer') summer();
    requestAnimationFrame(draw);
  }

  // Sweep the mouse along the bottom to roll the fallen snow into a ball.
  addEventListener('pointermove', e => {
    if (theme !== 'christmas' || e.clientY < H - 60) return;
    let ball = balls.find(b => Math.abs(b.x - e.clientX) < b.r + 30);
    let got = 0;
    const mid = Math.round(e.clientX / 8);
    for (let i = mid - 3; i <= mid + 3; i++) if (pile[i] > 0) { got += pile[i]; pile[i] = 0; }
    if (!ball && got > 2) balls.push(ball = { x: e.clientX, r: 4 });
    if (ball) { ball.x = e.clientX; ball.r = Math.min(45, Math.sqrt(ball.r * ball.r + got * 2)); }
  });
  addEventListener('dblclick', e => {
    balls = balls.filter(b => Math.hypot(e.clientX - b.x, e.clientY - (H - b.r)) > b.r + 4);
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
  addEventListener('resize', start);
  const saved = read();
  choose(['auto', 'christmas', 'winter', 'summer', 'off'].includes(saved) ? saved : 'auto');
  draw();
})();
~~~~

### FILE: app/static/postman/hrm-api-lab.json

~~~~
{
 "info": {
  "name": "HRM API Lab",
  "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
 },
 "variable": [
  {
   "key": "baseUrl",
   "value": "http://127.0.0.1:8000"
  },
  {
   "key": "token",
   "value": ""
  },
  {
   "key": "id",
   "value": ""
  }
 ],
 "item": [
  {
   "name": "01 Get token",
   "request": {
    "method": "POST",
    "url": "{{baseUrl}}/api/lab/token",
    "header": [
     {
      "key": "Content-Type",
      "value": "application/json"
     }
    ],
    "body": {
     "mode": "raw",
     "raw": "{\"username\": \"lab\", \"password\": \"lab123\"}"
    }
   },
   "event": [
    {
     "listen": "test",
     "script": {
      "exec": [
       "pm.test('status is 200', () => pm.response.to.have.status(200));",
       "pm.test('responds under 2s', () => pm.expect(pm.response.responseTime).to.be.below(2000));",
       "pm.collectionVariables.set('token', pm.response.json().token);"
      ]
     }
    }
   ]
  },
  {
   "name": "02 Reset data",
   "request": {
    "method": "POST",
    "url": "{{baseUrl}}/api/lab/reset",
    "header": [
     {
      "key": "Authorization",
      "value": "Bearer {{token}}"
     }
    ]
   },
   "event": [
    {
     "listen": "test",
     "script": {
      "exec": [
       "pm.test('status is 200', () => pm.response.to.have.status(200));",
       "pm.test('responds under 2s', () => pm.expect(pm.response.responseTime).to.be.below(2000));",
       ""
      ]
     }
    }
   ]
  },
  {
   "name": "03 List with query params",
   "request": {
    "method": "GET",
    "url": "{{baseUrl}}/api/lab/employees?department=QA&sort=salary&order=desc&page=1&limit=5",
    "header": [
     {
      "key": "Authorization",
      "value": "Bearer {{token}}"
     }
    ]
   },
   "event": [
    {
     "listen": "test",
     "script": {
      "exec": [
       "pm.test('status is 200', () => pm.response.to.have.status(200));",
       "pm.test('responds under 2s', () => pm.expect(pm.response.responseTime).to.be.below(2000));",
       "pm.test('only QA', () => pm.response.json().data.forEach(x => pm.expect(x.department).to.eql('QA')));",
       "pm.test('total header', () => pm.response.to.have.header('X-Total-Count'));"
      ]
     }
    }
   ]
  },
  {
   "name": "04 Create",
   "request": {
    "method": "POST",
    "url": "{{baseUrl}}/api/lab/employees",
    "header": [
     {
      "key": "Authorization",
      "value": "Bearer {{token}}"
     },
     {
      "key": "Content-Type",
      "value": "application/json"
     }
    ],
    "body": {
     "mode": "raw",
     "raw": "{\"first_name\": \"Tara\", \"last_name\": \"Sen\", \"email\": \"tara@lab.test\", \"department\": \"QA\", \"salary\": 50000}"
    }
   },
   "event": [
    {
     "listen": "test",
     "script": {
      "exec": [
       "pm.test('status is 201', () => pm.response.to.have.status(201));",
       "pm.test('responds under 2s', () => pm.expect(pm.response.responseTime).to.be.below(2000));",
       "pm.collectionVariables.set('id', pm.response.json().id);",
       "pm.test('email saved', () => pm.expect(pm.response.json().email).to.eql('tara@lab.test'));"
      ]
     }
    }
   ]
  },
  {
   "name": "05 Duplicate email",
   "request": {
    "method": "POST",
    "url": "{{baseUrl}}/api/lab/employees",
    "header": [
     {
      "key": "Authorization",
      "value": "Bearer {{token}}"
     },
     {
      "key": "Content-Type",
      "value": "application/json"
     }
    ],
    "body": {
     "mode": "raw",
     "raw": "{\"first_name\": \"Tara\", \"last_name\": \"Sen\", \"email\": \"tara@lab.test\", \"department\": \"QA\", \"salary\": 50000}"
    }
   },
   "event": [
    {
     "listen": "test",
     "script": {
      "exec": [
       "pm.test('status is 409', () => pm.response.to.have.status(409));",
       "pm.test('responds under 2s', () => pm.expect(pm.response.responseTime).to.be.below(2000));",
       ""
      ]
     }
    }
   ]
  },
  {
   "name": "06 Get by path param",
   "request": {
    "method": "GET",
    "url": "{{baseUrl}}/api/lab/employees/{{id}}",
    "header": [
     {
      "key": "Authorization",
      "value": "Bearer {{token}}"
     }
    ]
   },
   "event": [
    {
     "listen": "test",
     "script": {
      "exec": [
       "pm.test('status is 200', () => pm.response.to.have.status(200));",
       "pm.test('responds under 2s', () => pm.expect(pm.response.responseTime).to.be.below(2000));",
       "pm.test('schema', () => pm.response.to.have.jsonSchema({type:'object', required:['id','email','salary']}));"
      ]
     }
    }
   ]
  },
  {
   "name": "07 Replace with PUT",
   "request": {
    "method": "PUT",
    "url": "{{baseUrl}}/api/lab/employees/{{id}}",
    "header": [
     {
      "key": "Authorization",
      "value": "Bearer {{token}}"
     },
     {
      "key": "Content-Type",
      "value": "application/json"
     }
    ],
    "body": {
     "mode": "raw",
     "raw": "{\"first_name\": \"Tara\", \"last_name\": \"Sen\", \"email\": \"tara@lab.test\", \"department\": \"IT\", \"salary\": 50000}"
    }
   },
   "event": [
    {
     "listen": "test",
     "script": {
      "exec": [
       "pm.test('status is 200', () => pm.response.to.have.status(200));",
       "pm.test('responds under 2s', () => pm.expect(pm.response.responseTime).to.be.below(2000));",
       ""
      ]
     }
    }
   ]
  },
  {
   "name": "08 Update with PATCH",
   "request": {
    "method": "PATCH",
    "url": "{{baseUrl}}/api/lab/employees/{{id}}",
    "header": [
     {
      "key": "Authorization",
      "value": "Bearer {{token}}"
     },
     {
      "key": "Content-Type",
      "value": "application/json"
     }
    ],
    "body": {
     "mode": "raw",
     "raw": "{\"salary\": 65000}"
    }
   },
   "event": [
    {
     "listen": "test",
     "script": {
      "exec": [
       "pm.test('status is 200', () => pm.response.to.have.status(200));",
       "pm.test('responds under 2s', () => pm.expect(pm.response.responseTime).to.be.below(2000));",
       "pm.test('salary changed', () => pm.expect(pm.response.json().salary).to.eql(65000));"
      ]
     }
    }
   ]
  },
  {
   "name": "09 Invalid body",
   "request": {
    "method": "POST",
    "url": "{{baseUrl}}/api/lab/employees",
    "header": [
     {
      "key": "Authorization",
      "value": "Bearer {{token}}"
     },
     {
      "key": "Content-Type",
      "value": "application/json"
     }
    ],
    "body": {
     "mode": "raw",
     "raw": "{\"first_name\": \"\"}"
    }
   },
   "event": [
    {
     "listen": "test",
     "script": {
      "exec": [
       "pm.test('status is 422', () => pm.response.to.have.status(422));",
       "pm.test('responds under 2s', () => pm.expect(pm.response.responseTime).to.be.below(2000));",
       ""
      ]
     }
    }
   ]
  },
  {
   "name": "10 No auth",
   "request": {
    "method": "POST",
    "url": "{{baseUrl}}/api/lab/employees",
    "header": [
     {
      "key": "Content-Type",
      "value": "application/json"
     }
    ],
    "body": {
     "mode": "raw",
     "raw": "{\"first_name\": \"Tara\", \"last_name\": \"Sen\", \"email\": \"tara@lab.test\", \"department\": \"QA\", \"salary\": 50000}"
    }
   },
   "event": [
    {
     "listen": "test",
     "script": {
      "exec": [
       "pm.test('status is 401', () => pm.response.to.have.status(401));",
       "pm.test('responds under 2s', () => pm.expect(pm.response.responseTime).to.be.below(2000));",
       ""
      ]
     }
    }
   ]
  },
  {
   "name": "11 Delete",
   "request": {
    "method": "DELETE",
    "url": "{{baseUrl}}/api/lab/employees/{{id}}",
    "header": [
     {
      "key": "Authorization",
      "value": "Bearer {{token}}"
     }
    ]
   },
   "event": [
    {
     "listen": "test",
     "script": {
      "exec": [
       "pm.test('status is 204', () => pm.response.to.have.status(204));",
       "pm.test('responds under 2s', () => pm.expect(pm.response.responseTime).to.be.below(2000));",
       ""
      ]
     }
    }
   ]
  },
  {
   "name": "12 Get deleted",
   "request": {
    "method": "GET",
    "url": "{{baseUrl}}/api/lab/employees/{{id}}",
    "header": [
     {
      "key": "Authorization",
      "value": "Bearer {{token}}"
     }
    ]
   },
   "event": [
    {
     "listen": "test",
     "script": {
      "exec": [
       "pm.test('status is 404', () => pm.response.to.have.status(404));",
       "pm.test('responds under 2s', () => pm.expect(pm.response.responseTime).to.be.below(2000));",
       ""
      ]
     }
    }
   ]
  }
 ]
}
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
    LoginPage(context.new_page()).open().login(USERNAME, PASSWORD)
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

### FILE: automation/pages/__init__.py

~~~~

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

    def edit(self, email, **changes):
        self.row(email).get_by_role("link", name="Edit").click()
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

### FILE: automation/requirements.txt

~~~~
pytest
pytest-playwright
pytest-html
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

### FILE: automation/utils/__init__.py

~~~~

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

>>>>>>> 3aa086c (update v12)
