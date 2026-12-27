import uuid

import pytest
from playwright.sync_api import expect

from pages.leave_page import LeavePage


@pytest.mark.regression
@pytest.mark.parametrize("button, status", [("Approve", "approved"), ("Reject", "rejected")])
def test_leave_decision(logged_in, employee, button, status):
    page = LeavePage(logged_in).open()
    reason = uuid.uuid4().hex
    page.by("leave-employee").select_option(label=f"{employee['first_name']} {employee['last_name']}")
    page.request("2027-02-01", "2027-02-02", reason)
    page.row(reason).get_by_role("button", name=button).click()
    expect(page.row(reason)).to_contain_text(status)


@pytest.mark.regression
def test_end_before_start(logged_in, employee):
    page = LeavePage(logged_in).open()
    page.request("2027-02-05", "2027-02-01", "bad dates")
    expect(page.by("message")).to_have_text("End date is before start date")
