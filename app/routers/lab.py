"""API testing lab: its own database (api_lab.db), tokens and routes."""
import hashlib
import hmac
import os
import secrets

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request, Response
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import create_engine, func, or_, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from ..database import DATA
from .pages import page

engine = create_engine(f"sqlite:///{DATA}api_lab.db", connect_args={"check_same_thread": False})
router = APIRouter()
SECRET = (os.getenv("SECRET_KEY") or secrets.token_hex(32)).encode()


def sign(value: str) -> str:
    """Signed tokens need no storage, so any server instance can check them."""
    return f"{value}.{hmac.new(SECRET, value.encode(), hashlib.sha256).hexdigest()}"


def valid(token: str) -> bool:
    return hmac.compare_digest(token.encode(), sign(token.split(".")[0]).encode())
API_KEY = "lab-key-123"
SEED = [("Maya", "Iyer", "QA", 52000), ("Noah", "Kim", "IT", 68000), ("Omar", "Ali", "HR", 47000),
        ("Priya", "Nair", "QA", 61000), ("Liam", "Fox", "Sales", 45000), ("Sara", "Diaz", "IT", 73000)]


class Base(DeclarativeBase):
    pass


class Staff(Base):
    __tablename__ = "staff"
    id: Mapped[int] = mapped_column(primary_key=True)
    first_name: Mapped[str]
    last_name: Mapped[str]
    email: Mapped[str] = mapped_column(unique=True)
    department: Mapped[str]
    salary: Mapped[int]


class Post(Base):
    __tablename__ = "posts"
    id: Mapped[int] = mapped_column(primary_key=True)
    employee_id: Mapped[int]
    title: Mapped[str]
    body: Mapped[str]


POSTS = [(1, "Release notes", "Version one is ready."), (1, "Test plan", "Smoke tests first."),
         (2, "Welcome", "Hello from IT."), (4, "Bug found", "The total is wrong.")]


def reset_data():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        db.add_all(Staff(first_name=f, last_name=l, department=d, salary=s,
                         email=f"{f.lower()}@lab.test") for f, l, d, s in SEED)
        db.add_all(Post(employee_id=e, title=t, body=b) for e, t, b in POSTS)
        db.commit()


Base.metadata.create_all(engine)
with Session(engine) as _db:
    empty = not _db.scalar(select(func.count(Staff.id)))
if empty:
    reset_data()


def db_session():
    with Session(engine) as db:
        yield db


class PostIn(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    employee_id: int = Field(ge=1)
    title: str = Field(min_length=1, max_length=80)
    body: str = Field(min_length=1, max_length=500)


class PostPatch(PostIn):
    employee_id: int = Field(None, ge=1)
    title: str = Field(None, min_length=1, max_length=80)
    body: str = Field(None, min_length=1, max_length=500)


class EmployeeIn(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    first_name: str = Field(min_length=1, max_length=50)
    last_name: str = Field(min_length=1, max_length=50)
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", max_length=100)
    department: str = Field(pattern="^(QA|IT|HR|Sales|Finance)$")
    salary: int = Field(ge=0, le=10_000_000)


class EmployeePatch(EmployeeIn):
    first_name: str = Field(None, min_length=1, max_length=50)
    last_name: str = Field(None, min_length=1, max_length=50)
    email: str = Field(None, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", max_length=100)
    department: str = Field(None, pattern="^(QA|IT|HR|Sales|Finance)$")
    salary: int = Field(None, ge=0, le=10_000_000)


class Credentials(BaseModel):
    username: str
    password: str


def auth(authorization: str = Header(""), x_api_key: str = Header("")):
    if x_api_key != API_KEY and not valid(authorization.removeprefix("Bearer ")):
        raise HTTPException(401, "Send a Bearer token or X-API-Key")


def find(emp_id: int, db: Session = Depends(db_session)) -> Staff:
    item = db.get(Staff, emp_id)
    if not item:
        raise HTTPException(404, "Employee not found")
    return item


def out(e: Staff):
    return {c.name: getattr(e, c.name) for c in Staff.__table__.columns}


def save(db: Session, item: Staff, data: dict):
    if "email" in data and db.scalar(select(Staff).where(Staff.email == data["email"], Staff.id != (item.id or 0))):
        raise HTTPException(409, "Email already exists")
    for key, value in data.items():
        setattr(item, key, value)
    item = db.merge(item)
    db.commit()
    return out(item)


@router.get("/api-testing", include_in_schema=False)
def lab_page(request: Request):
    return page(request, "api.html", key=API_KEY)


api = APIRouter(prefix="/api/lab", tags=["API lab"])


@api.post("/token")
def token(body: Credentials):
    if (body.username, body.password) != ("lab", "lab123"):
        raise HTTPException(401, "Wrong username or password")
    return {"token": sign(secrets.token_hex(16)), "type": "Bearer"}


@api.get("/employees")
def list_employees(response: Response, search: str = "", department: str = "",
                   sort: str = Query("id", pattern="^(id|first_name|salary)$"),
                   order: str = Query("asc", pattern="^(asc|desc)$"),
                   page_no: int = Query(1, alias="page", ge=1),
                   limit: int = Query(10, ge=1, le=50), db: Session = Depends(db_session)):
    q = select(Staff)
    if search:
        q = q.where(or_(Staff.first_name.icontains(search), Staff.last_name.icontains(search)))
    if department:
        q = q.where(Staff.department == department)
    total = db.scalar(select(func.count()).select_from(q.subquery()))
    column = getattr(Staff, sort)
    q = q.order_by(column.desc() if order == "desc" else column).offset((page_no - 1) * limit).limit(limit)
    response.headers["X-Total-Count"] = str(total)
    return {"total": total, "page": page_no, "limit": limit, "data": [out(e) for e in db.scalars(q)]}


@api.get("/employees/{emp_id}")
def get_employee(item: Staff = Depends(find)):
    return out(item)


@api.post("/employees", status_code=201, dependencies=[Depends(auth)])
def create(body: EmployeeIn, response: Response, db: Session = Depends(db_session)):
    result = save(db, Staff(), body.model_dump())
    response.headers["Location"] = f"/api/lab/employees/{result['id']}"
    return result


@api.put("/employees/{emp_id}", dependencies=[Depends(auth)])
def replace(body: EmployeeIn, item: Staff = Depends(find), db: Session = Depends(db_session)):
    return save(db, item, body.model_dump())


@api.patch("/employees/{emp_id}", dependencies=[Depends(auth)])
def update(body: EmployeePatch, item: Staff = Depends(find), db: Session = Depends(db_session)):
    data = body.model_dump(exclude_unset=True)
    if not data:
        raise HTTPException(400, "Nothing to update")
    return save(db, item, data)


@api.delete("/employees/{emp_id}", status_code=204, dependencies=[Depends(auth)])
def delete(item: Staff = Depends(find), db: Session = Depends(db_session)):
    db.delete(db.merge(item))
    db.commit()


@api.post("/reset", dependencies=[Depends(auth)])
def reset():
    reset_data()
    return {"message": "Data reset", "count": len(SEED)}


def find_post(post_id: int, db: Session = Depends(db_session)) -> Post:
    item = db.get(Post, post_id)
    if not item:
        raise HTTPException(404, "Post not found")
    return item


def save_post(db: Session, item: Post, data: dict):
    if "employee_id" in data and not db.get(Staff, data["employee_id"]):
        raise HTTPException(422, "No employee with that employee_id")
    for key, value in data.items():
        setattr(item, key, value)
    item = db.merge(item)
    db.commit()
    return {c.name: getattr(item, c.name) for c in Post.__table__.columns}


@api.get("/posts")
def list_posts(employee_id: int | None = None, search: str = "", db: Session = Depends(db_session)):
    q = select(Post)
    if employee_id:
        q = q.where(Post.employee_id == employee_id)
    if search:
        q = q.where(Post.title.icontains(search))
    return [{c.name: getattr(p, c.name) for c in Post.__table__.columns} for p in db.scalars(q)]


@api.get("/posts/{post_id}")
def get_post(item: Post = Depends(find_post)):
    return {c.name: getattr(item, c.name) for c in Post.__table__.columns}


@api.post("/posts", status_code=201, dependencies=[Depends(auth)])
def create_post(body: PostIn, db: Session = Depends(db_session)):
    return save_post(db, Post(), body.model_dump())


@api.put("/posts/{post_id}", dependencies=[Depends(auth)])
def replace_post(body: PostIn, item: Post = Depends(find_post), db: Session = Depends(db_session)):
    return save_post(db, item, body.model_dump())


@api.patch("/posts/{post_id}", dependencies=[Depends(auth)])
def update_post(body: PostPatch, item: Post = Depends(find_post), db: Session = Depends(db_session)):
    data = body.model_dump(exclude_unset=True)
    if not data:
        raise HTTPException(400, "Nothing to update")
    return save_post(db, item, data)


@api.delete("/posts/{post_id}", status_code=204, dependencies=[Depends(auth)])
def delete_post(item: Post = Depends(find_post), db: Session = Depends(db_session)):
    db.delete(db.merge(item))
    db.commit()


# ---- Deliberate API defects. Do not fix: tests are meant to fail here. ----
@api.get("/buggy/employees")
def bug_list(department: str = "", order: str = "asc", db: Session = Depends(db_session)):
    rows = [out(e) for e in db.scalars(select(Staff).order_by(Staff.salary))]  # ignores order
    return {"total": len(rows) + 1, "data": rows}  # wrong total, ignores department


@api.get("/buggy/employees/{emp_id}")
def bug_get(emp_id: int, db: Session = Depends(db_session)):
    item = db.get(Staff, emp_id)
    return {**out(item), "salary": str(item.salary)} if item else None  # string salary, 200 for missing


@api.post("/buggy/employees", status_code=200)  # should be 201
def bug_create(body: dict):
    return {"id": 999, **body}  # no validation


@api.delete("/buggy/employees/{emp_id}", status_code=200)  # should be 204 and delete
def bug_delete(emp_id: int):
    return {"message": "Deleted"}


router.include_router(api)
