"""Runs the API framework from the web page. Only known test files can be run."""
import ast, json, os, secrets, subprocess, sys, threading, time
from pathlib import Path
from xml.etree import ElementTree

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Employee, LeaveRequest

router = APIRouter(prefix="/api-testing", include_in_schema=False)
ROOT = Path("api_automation")
REPORTS = ROOT / "reports"
HISTORY = REPORTS / "history.json"
lock = threading.Lock()
state = {"running": None, "results": {}, "error": ""}


def catalog():
    """Every tests/test_*.py file is a section; docstrings are the scenarios."""
    found = {}
    for file in sorted(ROOT.glob("tests/test_*.py")):
        tree = ast.parse(file.read_text(encoding="utf-8"))
        found[file.stem[5:]] = [{"name": n.name, "title": ast.get_docstring(n) or n.name}
                                for n in tree.body if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")]
    return found


def execute(sections, base_url):
    try:
        for name in sections:
            state["running"] = name
            REPORTS.mkdir(exist_ok=True)
            xml = REPORTS / f"{name}.xml"
            xml.unlink(missing_ok=True)
            done = subprocess.run(
                [sys.executable, "-m", "pytest", "-c", str(ROOT / "pytest.ini"), "--rootdir", str(ROOT),
                 str(ROOT / "tests" / f"test_{name}.py"), "-q", "-p", "no:cacheprovider",
                 f"--junitxml={xml}", f"--html={REPORTS / (name + '.html')}", "--self-contained-html"],
                env={**os.environ, "BASE_URL": base_url}, capture_output=True, text=True, timeout=120)
            if not xml.exists():
                state["error"] = (done.stdout + done.stderr)[-600:]
                continue
            rows = []
            for case in ElementTree.parse(xml).iter("testcase"):
                bad = case.find("failure")
                bad = case.find("error") if bad is None else bad
                rows.append({"name": case.get("name"), "time": round(float(case.get("time", 0)), 2),
                             "message": "" if bad is None else (bad.get("message") or "")[:300],
                             "status": "passed" if bad is None else "failed"})
            state["results"][name] = {"rows": rows, "at": time.strftime("%H:%M:%S")}
            past = json.loads(HISTORY.read_text()) if HISTORY.exists() else []
            passed = sum(r["status"] == "passed" for r in rows)
            past.append({"at": time.strftime("%d %b %H:%M"), "section": name, "passed": passed, "failed": len(rows) - passed})
            HISTORY.write_text(json.dumps(past[-200:]))
    except Exception as error:
        state["error"] = str(error)[:600]
    finally:
        state["running"] = None
        lock.release()


def signed_in(request: Request):
    if "user" not in request.session:
        raise HTTPException(401, "Log in first")


@router.get("/status", dependencies=[Depends(signed_in)])
def status(request: Request, db: Session = Depends(get_db)):
    people = db.query(Employee).all()
    names = {e.id: f"{e.first_name} {e.last_name}" for e in people}
    return {**state, "catalog": catalog(), "csrf": request.session.setdefault("csrf", secrets.token_hex(16)),
            "data": {"employees": [f"#{e.id} {names[e.id]} · {e.department}" for e in people],
                     "leave": [f"#{x.id} {names.get(x.employee_id)} · {x.status}" for x in db.query(LeaveRequest)]}}


@router.post("/run/{section}", dependencies=[Depends(signed_in)], status_code=202)
def run(section: str, request: Request, x_csrf: str = Header("")):
    if os.getenv("VERCEL"):
        raise HTTPException(503, "Running tests is available on your computer only")
    if not x_csrf or x_csrf != request.session.get("csrf"):
        raise HTTPException(403, "Refresh the page")
    known = list(catalog())
    if section != "all" and section not in known:
        raise HTTPException(404, "Unknown section")
    if not lock.acquire(blocking=False):
        raise HTTPException(409, "A run is already in progress")
    state["error"] = ""
    state["running"] = section
    threading.Thread(target=execute, args=(known if section == "all" else [section], str(request.base_url).rstrip("/")),
                     daemon=True).start()
    return {"started": section}


@router.get("/report/{section}", dependencies=[Depends(signed_in)])
def report(section: str):
    path = REPORTS / f"{section}.html"
    if section not in catalog() or not path.exists():
        raise HTTPException(404, "Run this section first")
    return FileResponse(path)
