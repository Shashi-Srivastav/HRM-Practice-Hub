from pages.base_page import BasePage


class LeavePage(BasePage):
    PATH = "/automation/leave"

    def request(self, start, end, reason):
        self.by("leave-start").fill(start)
        self.by("leave-end").fill(end)
        self.by("leave-reason").fill(reason)
        self.by("leave-submit").click()

    def row(self, reason):
        return self.by("leave-row").filter(has_text=reason)
