from .auth import hash_password
from .database import Base, SessionLocal, engine
from .models import Employee, User

PEOPLE = [("Asha", "Rao", "QA", "Tester"), ("Ben", "Cole", "HR", "Recruiter"),
          ("Chen", "Li", "IT", "Developer"), ("Dina", "Shah", "Sales", "Executive"),
          ("Evan", "Moss", "Finance", "Analyst")]


def seed():
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        if db.query(User).first():
            return
        db.add(User(username="admin", password_hash=hash_password("admin123")))
        for first, last, dept, title in PEOPLE:
            db.add(Employee(first_name=first, last_name=last, department=dept,
                            job_title=title, email=f"{first.lower()}@example.com"))
        db.commit()
