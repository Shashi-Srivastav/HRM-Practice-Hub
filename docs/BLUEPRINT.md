# HRM Practice Hub: Project Blueprint

Blueprint only, no code built yet · 23 December 2026

## Instructions for any AI model

You are helping a fresher build this project as a job portfolio for test automation roles. Read this whole document first. Check **Progress tracker** to see what is done, then continue from the first unchecked item. Do one step at a time, explain it simply, and give complete files. Do not change the tech stack, folder structure or names unless the owner asks. At the end of each session, give the updated Progress tracker and Session log.

## Goal and scope

A small HR management web app inspired by OrangeHRM, with its own name and design, that the owner builds and then tests.

- In scope now: login, logout, dashboard, employee add/view/edit/delete, simple leave request, UI automation section, API testing section.
- Not now: payroll, attendance, email, file upload, complex roles.
- Later: new sections added without rewriting the old ones.

## Tech stack

| Layer | Choice |
| --- | --- |
| Backend | Python, FastAPI |
| Database | SQLite with SQLAlchemy |
| Frontend | Jinja2 templates, HTML, CSS, JavaScript |
| Login | Session cookie for website, Bearer token for API |
| UI automation | Playwright, pytest, Page Object Model |
| API testing | Postman, pytest with requests |
| CI and code | Git, GitHub Actions |

## Website map

Top navigation: Home | HRM App | UI Automation | API Testing | Coming Soon

```
Home (/)
├── HRM App
│   ├── Login (/login)
│   ├── Dashboard (/dashboard)
│   ├── Employees (/employees)
│   ├── Leave (/leave)
│   └── Logout (/logout)
├── UI Automation (/automation)
│   └── Practice page: inputs, dropdown, checkbox, alert, table, delayed button
├── API Testing (/api-testing)
│   ├── Endpoint guide
│   └── Swagger docs (/docs)
└── Coming Soon (/future)
```

Public pages: Home, Login, UI Automation, API Testing, Coming Soon. Dashboard, Employees and Leave need login.

## Flowcharts

### System architecture

```
Browser user ──┐
Playwright ────┼──> Web pages (Jinja2) ──┐
               │                         ├──> FastAPI logic ──> SQLite
Postman ───────┼──> REST API (/api) ─────┘
pytest API ────┘
```

### Login and logout

```
Open /login
     │
Enter username and password
     │
Credentials correct? ── No ──> Show error, stay on /login
     │ Yes
Create session ──> /dashboard ──> Use app ──> Logout
                                               │
                              Clear session ──> /login
```

### Build order

```
Setup ─> Database ─> API ─> Web pages ─> API tests ─> UI tests ─> CI ─> Deploy
```

## Folder structure

```
hrm-practice-hub/
├── app/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── auth.py
│   ├── routers/        (pages.py, auth.py, employees.py, leave.py)
│   ├── templates/      (base.html and one file per page)
│   └── static/         (css/, js/)
├── tests/
│   ├── conftest.py
│   ├── api/            (test_auth.py, test_employees.py, test_leave.py)
│   └── ui/
│       ├── pages/      (login_page.py, dashboard_page.py, employee_page.py)
│       └── tests/      (test_login.py, test_employees.py)
├── postman/            (collection and environment JSON)
├── docs/BLUEPRINT.md
├── .github/workflows/tests.yml
├── requirements.txt
├── .env.example
└── README.md
```

## Data model

| Table | Fields |
| --- | --- |
| users | id, username, password_hash, role |
| employees | id, first_name, last_name, email (unique), department, job_title |
| leave_requests | id, employee_id, start_date, end_date, reason, status |

Seed one demo account and five sample employees. Use fake data only.

## API endpoints

| Method | Path | Purpose | Success |
| --- | --- | --- | --- |
| POST | /api/auth/login | Get token | 200 |
| POST | /api/auth/logout | End token | 204 |
| GET | /api/employees | List | 200 |
| GET | /api/employees/{id} | View one | 200 |
| POST | /api/employees | Add | 201 |
| PUT | /api/employees/{id} | Edit | 200 |
| DELETE | /api/employees/{id} | Delete | 204 |
| GET | /api/leave | List leave | 200 |
| POST | /api/leave | Request leave | 201 |
| PATCH | /api/leave/{id} | Approve or reject | 200 |

Expected errors: 401 not logged in, 404 not found, 409 duplicate email, 422 invalid input. All paths except login need a token.

## Test plan

- UI: valid login, wrong password, empty fields, logout, opening dashboard without login, navigation links, add, edit and delete employee.
- API: every endpoint's success case, missing token, invalid body, unknown id, duplicate email, create then read then delete.
- Rules: give every button and input a `data-testid`; each test creates its own data and runs independently; no fixed sleeps.

## Progress tracker

- [x] 1. Project setup, virtual environment, Git repository
- [x] 2. Database models and seed data
- [x] 3. Login and logout API
- [ ] 4. Employee and leave API
- [x] 5. Base layout and navigation
- [ ] 6. Login, dashboard, employee and leave pages
- [ ] 7. UI Automation practice page and API Testing page
- [ ] 8. Postman collection
- [ ] 9. pytest API tests
- [ ] 10. Playwright UI tests
- [ ] 11. GitHub Actions, README with screenshots
- [ ] 12. Deploy online

## Adding a new section later

Add one router, one template, one navigation link and its tests. Then update Website map and Progress tracker here.

## Session log

| Date | Work done | Next step |
| --- | --- | --- |
| 23 Dec 2026 | Blueprint created | Step 1 |
| 23 Dec 2026 | Steps 1-3 and 5; step 6 partly (login, dashboard) | Step 4 |
