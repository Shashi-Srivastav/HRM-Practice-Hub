from playwright.sync_api import expect

from pages.base_page import BasePage


class EmployeePage(BasePage):
    PATH = "/automation/employees"

    def row(self, email):
        return self.by("employee-row").filter(has_text=email)

    def fill(self, data):
        for field in ("first_name", "last_name", "email", "job_title"):
            self.by(f"emp-{field}").fill(data[field])
        self.by("emp-department").select_option(data["department"])

    def add(self, data):
        self.fill(data)
        self.by("emp-save").click()
        expect(self.by("message")).to_be_visible()  # the page updates without reloading

    def edit(self, email, **changes):
        self.row(email).get_by_role("link", name="Edit").click()
        expect(self.page.get_by_role("heading", name="Edit employee")).to_be_visible()
        for field, value in changes.items():
            self.by(f"emp-{field}").fill(value)
        self.by("emp-save").click()

    def delete(self, email):
        self.page.once("dialog", lambda d: d.accept())
        self.row(email).get_by_role("button", name="Delete").click()

    def delete_if_present(self, email):
        if self.row(email).count():
            self.delete(email)

    def search(self, text):
        self.by("search-input").fill(text)
        self.by("search-button").click()
