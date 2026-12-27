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


@router.get("/framework")
def framework(request: Request):
    data = json.loads(Path("app/framework.json").read_text(encoding="utf-8"))
    live = Path("automation/reports/junit.xml")
    source = f"Snapshot of a run on {data['date']}"
    if live.exists():
        try:
            data["results"], source = read_results(live), "Your latest local run"
        except ElementTree.ParseError:
            pass
    passed = sum(r["status"] == "passed" for r in data["results"])
    return page(request, "framework.html", source=source, passed=passed,
                failed=len(data["results"]) - passed, has_report=Path("automation/reports/report.html").exists(), **data)


@router.get("/framework/report")
def framework_report(request: Request):
    report = Path("automation/reports/report.html")
    if "user" not in request.session:
        return go("/login")
    return FileResponse(report) if report.exists() else go("/framework")


@router.get("/future")
def soon(request: Request):
    return page(request, "soon.html")
