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
