"""REST API over the same data as the UI pages (hrm.db)."""
from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Employee, LeaveRequest
from .auth import require_token

router = APIRouter(prefix="/api", tags=["HRM API"], dependencies=[Depends(require_token)])


class EmployeeIn(BaseModel):
    first_name: str = Field(min_length=1, max_length=50)
    last_name: str = Field(min_length=1, max_length=50)
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+$", max_length=100)
    department: str = Field(min_length=1, max_length=40)
    job_title: str = Field(min_length=1, max_length=60)


class LeaveIn(BaseModel):
    employee_id: int
    start_date: date
    end_date: date
    reason: str = Field(min_length=1, max_length=200)


class Decision(BaseModel):
    status: Literal["approved", "rejected"]


def out(row):
    return {c.name: getattr(row, c.name) for c in row.__table__.columns}


def find(db, model, key):
    row = db.get(model, key)
    if not row:
        raise HTTPException(404, "Not found")
    return row


def save_employee(db, row, body):
    other = db.query(Employee).filter_by(email=body.email).first()
    if other and other.id != row.id:
        raise HTTPException(409, "Email already exists")
    for key, value in body.model_dump().items():
        setattr(row, key, value)
    db.add(row)
    db.commit()
    return out(row)


@router.get("/employees")
def employees(db: Session = Depends(get_db)):
    return [out(e) for e in db.query(Employee)]


@router.get("/employees/{key}")
def employee(key: int, db: Session = Depends(get_db)):
    return out(find(db, Employee, key))


@router.post("/employees", status_code=201)
def add_employee(body: EmployeeIn, db: Session = Depends(get_db)):
    return save_employee(db, Employee(), body)


@router.put("/employees/{key}")
def edit_employee(key: int, body: EmployeeIn, db: Session = Depends(get_db)):
    return save_employee(db, find(db, Employee, key), body)


@router.delete("/employees/{key}", status_code=204)
def remove_employee(key: int, db: Session = Depends(get_db)):
    row = find(db, Employee, key)
    db.query(LeaveRequest).filter_by(employee_id=key).delete()
    db.delete(row)
    db.commit()


@router.get("/leave")
def leave(db: Session = Depends(get_db)):
    return [out(x) for x in db.query(LeaveRequest)]


@router.post("/leave", status_code=201)
def add_leave(body: LeaveIn, db: Session = Depends(get_db)):
    find(db, Employee, body.employee_id)
    if body.end_date < body.start_date:
        raise HTTPException(422, "End date is before start date")
    row = LeaveRequest(**body.model_dump())
    db.add(row)
    db.commit()
    return out(row)


@router.patch("/leave/{key}")
def decide(key: int, body: Decision, db: Session = Depends(get_db)):
    row = find(db, LeaveRequest, key)
    row.status = body.status
    db.commit()
    return out(row)
