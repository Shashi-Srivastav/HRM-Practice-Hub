from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from ..auth import check_password
from ..database import get_db
from ..models import Employee, User

router = APIRouter(include_in_schema=False)
templates = Jinja2Templates(directory="app/templates")


def page(request, name, status=200, **data):
    return templates.TemplateResponse(request, name, data, status_code=status)


@router.get("/")
def home(request: Request):
    return page(request, "home.html")


@router.get("/login")
def login_form(request: Request):
    return page(request, "login.html")


@router.post("/login")
def login(request: Request, username: str = Form(""), password: str = Form(""),
          db: Session = Depends(get_db)):
    user = db.query(User).filter_by(username=username).first()
    if not user or not check_password(password, user.password_hash):
        return page(request, "login.html", 401, error="Wrong username or password.")
    request.session["user"] = user.username
    return RedirectResponse("/dashboard", 303)


@router.get("/dashboard")
def dashboard(request: Request, db: Session = Depends(get_db)):
    if "user" not in request.session:
        return RedirectResponse("/login", 303)
    return page(request, "dashboard.html", employees=db.query(Employee).all())


@router.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/login", 303)


# Placeholders until steps 6 and 7
@router.get("/employees")
@router.get("/leave")
@router.get("/automation")
@router.get("/api-testing")
@router.get("/future")
def soon(request: Request):
    if request.url.path in ("/employees", "/leave") and "user" not in request.session:
        return RedirectResponse("/login", 303)
    return page(request, "soon.html")
