"""Each test states the correct requirement, so it fails while the defect exists."""
import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.bug


@pytest.fixture
def bugs(logged_in):
    logged_in.goto("/automation/bugs")
    return logged_in


def test_bug01_total(bugs):
    expect(bugs.get_by_test_id("bug-total")).to_have_text("200", timeout=2000)


def test_bug02_counter(bugs):
    bugs.get_by_test_id("bug-count-btn").click()
    expect(bugs.get_by_test_id("bug-count")).to_have_text("1", timeout=2000)


def test_bug03_email(bugs):
    bugs.get_by_test_id("bug-email").fill("not-an-email")
    bugs.get_by_test_id("bug-email-btn").click()
    expect(bugs.get_by_test_id("bug-email-msg")).not_to_have_text("Subscribed", timeout=2000)


def test_bug04_select_all(bugs):
    bugs.get_by_test_id("bug-all").check()
    expect(bugs.get_by_test_id("bug-item-3")).to_be_checked(timeout=2000)


def test_bug05_spelling(bugs):
    expect(bugs.get_by_test_id("bug-label")).to_have_text("Submit", timeout=2000)


def test_bug06_password_hidden(bugs):
    expect(bugs.get_by_test_id("bug-password")).to_have_attribute("type", "password", timeout=2000)


def test_bug07_sort(bugs):
    bugs.get_by_test_id("bug-sort-btn").click()
    expect(bugs.get_by_test_id("bug-list").locator("li")).to_have_text(["9", "25", "100"], timeout=2000)


def test_bug08_save(bugs):
    bugs.get_by_test_id("bug-save").click()
    expect(bugs.get_by_test_id("bug-save-msg")).to_have_text("Saved", timeout=2000)
