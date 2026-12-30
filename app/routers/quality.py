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
