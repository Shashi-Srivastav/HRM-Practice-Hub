import os
import secrets
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from .routers import ai, auth, lab, pages
from .seed import seed

seed()
app = FastAPI(title="HRM Practice Hub")
app.add_middleware(SessionMiddleware, secret_key=os.getenv("SECRET_KEY") or secrets.token_hex(32), same_site="strict")
app.mount("/static", StaticFiles(directory="app/static"), name="static")
app.include_router(lab.router)
app.include_router(auth.router)
app.include_router(pages.router)
app.include_router(ai.router)
