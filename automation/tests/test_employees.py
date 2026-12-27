import pytest
from playwright.sync_api import expect

from pages.employee_page import EmployeePage
from utils.data import new_employee


@pytest.mark.smoke
def test_create(logged_in, employee):
    expect(EmployeePage(logged_in).row(employee["email"])).to_be_visible()


@pytest.mark.regression
def test_update(logged_in, employee):
    page = EmployeePage(logged_in)
    page.edit(employee["email"], job_title="Lead")
    expect(page.row(employee["email"])).to_contain_text("Lead")


@pytest.mark.smoke
def test_delete(logged_in, employee):
    page = EmployeePage(logged_in)
    page.delete(employee["email"])
    expect(page.row(employee["email"])).to_have_count(0)


@pytest.mark.regression
def test_search(logged_in, employee):
    page = EmployeePage(logged_in)
    page.search(employee["last_name"])
    expect(page.by("employee-row")).to_have_count(1)


@pytest.mark.regression
def test_duplicate_email_refused(logged_in, employee):
    page = EmployeePage(logged_in)
    page.add(new_employee(email=employee["email"]))
    expect(page.by("message")).to_have_text("Email already exists")


@pytest.mark.regression
def test_load_samples(logged_in):
    page = EmployeePage(logged_in).open()
    page.by("load-sample-employees").click()
    expect(page.by("message")).to_contain_text("sample employees added")
