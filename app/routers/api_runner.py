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
