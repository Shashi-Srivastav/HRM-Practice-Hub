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
