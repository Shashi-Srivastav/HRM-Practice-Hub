def test_login_returns_token(api):
    """Valid login gives a Bearer token that works"""
    assert api.call("GET", "/api/employees").status_code == 200


def test_wrong_password(anonymous):
    """Wrong password is refused with 401"""
    body = {"username": "admin", "password": "wrong"}
    assert anonymous.call("POST", "/api/auth/login", json=body).status_code == 401


def test_no_token(anonymous):
    """A request without a token is refused with 401"""
    assert anonymous.call("GET", "/api/employees").status_code == 401
