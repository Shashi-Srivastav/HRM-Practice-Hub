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
