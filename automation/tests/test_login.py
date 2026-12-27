import pytest
from playwright.sync_api import expect

from config import PASSWORD, USERNAME
from pages.login_page import LoginPage


@pytest.mark.smoke
def test_valid_login_then_logout(page):
    LoginPage(page).open().login(USERNAME, PASSWORD)
    expect(page.get_by_test_id("page-title")).to_have_text("Employees")
    page.goto("/")
    expect(page.get_by_test_id("home-logout")).to_be_visible()
    page.get_by_test_id("nav-logout").click()
    expect(page.get_by_test_id("nav-login")).to_be_visible()


@pytest.mark.regression
def test_wrong_password(page):
    LoginPage(page).open().login(USERNAME, "wrong")
    expect(page.get_by_test_id("login-error")).to_be_visible()


@pytest.mark.regression
def test_protected_page_needs_login(page):
    page.goto("/automation/employees")
    expect(page.get_by_test_id("login-submit")).to_be_visible()
