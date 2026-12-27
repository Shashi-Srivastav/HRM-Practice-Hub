import re

import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.regression


def test_form_controls(logged_in, tmp_path):
    p = logged_in
    p.goto("/automation/forms")
    upload = tmp_path / "cv.txt"
    upload.write_text("sample")
    for test_id, value in [("text", "hello"), ("password", "pw"), ("number", "7"), ("date", "2027-01-01"),
                           ("textarea", "notes"), ("autosuggest", "Delhi"), ("slider", "80")]:
        p.get_by_test_id(test_id).fill(value)
    p.get_by_test_id("dropdown").select_option("India")
    p.get_by_test_id("multiselect").select_option(["Python", "SQL"])
    p.get_by_test_id("check-music").check()
    p.get_by_test_id("radio-2").check()
    p.get_by_test_id("upload").set_input_files(upload)
    expect(p.get_by_test_id("readonly")).not_to_be_editable()
    expect(p.get_by_test_id("disabled")).to_be_disabled()
    p.get_by_test_id("form-submit").click()
    for text in ["hello", "India", "Python", "Music", "Part time", "cv.txt"]:
        expect(p.get_by_test_id("form-result")).to_contain_text(text)
    p.get_by_test_id("form-reset").click()
    expect(p.get_by_test_id("text")).to_have_value("")


@pytest.mark.parametrize("button, expected", [("single", "Clicked"), ("double", "Double clicked"),
                                              ("context", "Right clicked")])
def test_clicks(logged_in, button, expected):
    logged_in.goto("/automation/actions")
    target = logged_in.get_by_test_id(f"btn-{button}")
    if button == "double":
        target.dblclick()
    else:
        target.click(button="right" if button == "context" else "left")
    expect(logged_in.get_by_test_id("action-result")).to_have_text(expected)


@pytest.mark.parametrize("button, accept, expected", [("alert", True, "Alert closed"),
    ("confirm", True, "Accepted"), ("confirm", False, "Dismissed"), ("prompt", True, "Prompt value: Asha")])
def test_dialogs(logged_in, button, accept, expected):
    logged_in.goto("/automation/actions")
    logged_in.once("dialog", lambda d: d.accept("Asha") if accept else d.dismiss())
    logged_in.get_by_test_id(f"btn-{button}").click()
    expect(logged_in.get_by_test_id("action-result")).to_have_text(expected)


def test_waits_window_download(logged_in):
    p = logged_in
    p.goto("/automation/actions")
    p.get_by_test_id("btn-delay").click()
    expect(p.get_by_test_id("delayed")).to_be_visible()
    p.get_by_test_id("btn-enable").click()
    expect(p.get_by_test_id("btn-target")).to_be_enabled()
    p.get_by_test_id("btn-toast").click()
    expect(p.get_by_test_id("toast")).to_be_visible()
    p.get_by_test_id("hover").hover()
    expect(p.get_by_test_id("tooltip")).to_be_visible()
    with p.expect_popup() as popup:
        p.get_by_test_id("new-tab").click()
    expect(popup.value).to_have_title(re.compile("HRM"))
    with p.expect_download() as download:
        p.get_by_test_id("download").click()
    assert download.value.suggested_filename == "sample.txt"


def test_widgets(logged_in):
    p = logged_in
    p.goto("/automation/widgets")
    p.get_by_test_id("modal-open").click()
    expect(p.get_by_test_id("modal")).to_be_visible()
    p.get_by_test_id("modal-close").click()
    p.get_by_test_id("tab-2").click()
    expect(p.get_by_test_id("tab-panel")).to_have_text("Job details")
    p.get_by_test_id("accordion").locator("summary").click()
    expect(p.get_by_text("Hidden policy text.")).to_be_visible()
    p.get_by_test_id("drag").drag_to(p.get_by_test_id("drop"))
    expect(p.get_by_test_id("drop")).to_have_text("Dropped!")
    p.get_by_test_id("add-item").click()
    expect(p.get_by_test_id("item-list").locator("li")).to_have_count(1)
    p.get_by_test_id("load").click()
    expect(p.get_by_test_id("load-result")).to_have_text("Data loaded")
    frame = p.frame_locator("[data-testid=iframe]")
    frame.get_by_test_id("frame-input").fill("in frame")
    frame.get_by_role("button").click()
    expect(frame.get_by_role("button")).to_have_text("Clicked")
    p.get_by_test_id("shadow-input").fill("in shadow")
    p.get_by_text("Row 30", exact=True).scroll_into_view_if_needed()
