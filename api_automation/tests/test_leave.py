import pytest


def request_leave(api, employee, start="2027-03-01", end="2027-03-02"):
    body = {"employee_id": employee["id"], "start_date": start, "end_date": end, "reason": "API test"}
    return api.call("POST", "/api/leave", json=body)


def test_request(api, employee):
    """A new leave request starts as pending"""
    response = request_leave(api, employee)
    assert response.status_code == 201 and response.json()["status"] == "pending"


def test_approve(api, employee):
    """A request can be approved"""
    key = request_leave(api, employee).json()["id"]
    assert api.call("PATCH", f"/api/leave/{key}", json={"status": "approved"}).json()["status"] == "approved"


def test_reject(api, employee):
    """A request can be rejected"""
    key = request_leave(api, employee).json()["id"]
    assert api.call("PATCH", f"/api/leave/{key}", json={"status": "rejected"}).json()["status"] == "rejected"


def test_bad_dates(api, employee):
    """End date before start date is refused with 422"""
    assert request_leave(api, employee, "2027-03-05", "2027-03-01").status_code == 422
