def test_salary_type(anonymous):
    """Lab bug: salary should be a number (expected to fail)"""
    assert isinstance(anonymous.call("GET", "/api/lab/buggy/employees/1").json()["salary"], int)


def test_missing_is_404(anonymous):
    """Lab bug: a missing employee should give 404 (expected to fail)"""
    assert anonymous.call("GET", "/api/lab/buggy/employees/9999").status_code == 404


def test_create_is_201(anonymous):
    """Lab bug: create should return 201 (expected to fail)"""
    assert anonymous.call("POST", "/api/lab/buggy/employees", json={"salary": 1}).status_code == 201
