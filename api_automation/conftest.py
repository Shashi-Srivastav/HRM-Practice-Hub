import os, uuid

import pytest
import requests

BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:8000")


class Client:
    def __init__(self, token=None):
        self.session = requests.Session()
        if token:
            self.session.headers["Authorization"] = f"Bearer {token}"

    def call(self, method, path, **kwargs):
        return self.session.request(method, BASE_URL + path, timeout=10, **kwargs)


@pytest.fixture(scope="session")
def anonymous():
    return Client()


@pytest.fixture(scope="session")
def api():
    login = {"username": os.getenv("HRM_USER", "admin"), "password": os.getenv("HRM_PASSWORD", "admin123")}
    response = Client().call("POST", "/api/auth/login", json=login)
    assert response.status_code == 200, response.text
    return Client(response.json()["token"])


def employee_body():
    tag = uuid.uuid4().hex[:8]
    return {"first_name": "Api", "last_name": tag, "email": f"api.{tag}@test.local",
            "department": "QA", "job_title": "Tester"}


@pytest.fixture
def employee(api):
    """A new employee for one test, deleted afterwards."""
    response = api.call("POST", "/api/employees", json=employee_body())
    assert response.status_code == 201, response.text
    yield response.json()
    api.call("DELETE", f"/api/employees/{response.json()['id']}")
