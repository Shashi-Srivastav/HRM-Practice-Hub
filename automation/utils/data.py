import uuid


def new_employee(**changes):
    tag = uuid.uuid4().hex[:8]
    return {"first_name": "Auto", "last_name": tag, "email": f"auto.{tag}@test.local",
            "department": "QA", "job_title": "Tester", **changes}
