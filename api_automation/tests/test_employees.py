from conftest import employee_body


def test_create(api, employee):
    """Create returns the saved employee"""
    assert api.call("GET", f"/api/employees/{employee['id']}").json() == employee


def test_update(api, employee):
    """Update changes the job title"""
    response = api.call("PUT", f"/api/employees/{employee['id']}", json={**employee, "job_title": "Lead"})
    assert response.status_code == 200 and response.json()["job_title"] == "Lead"


def test_delete(api, employee):
    """Delete returns 204 and the record is gone"""
    path = f"/api/employees/{employee['id']}"
    assert api.call("DELETE", path).status_code == 204
    assert api.call("GET", path).status_code == 404


def test_duplicate_email(api, employee):
    """A repeated email is refused with 409"""
    body = {**employee_body(), "email": employee["email"]}
    assert api.call("POST", "/api/employees", json=body).status_code == 409


def test_invalid_body(api):
    """Missing fields are refused with 422"""
    assert api.call("POST", "/api/employees", json={"first_name": "x"}).status_code == 422


def test_every_live_employee(api):
    """Every employee currently in the app can be read by id"""
    for row in api.call("GET", "/api/employees").json():
        assert api.call("GET", f"/api/employees/{row['id']}").json() == row
