from pages.base_page import BasePage


class LoginPage(BasePage):
    PATH = "/login"

    def login(self, username, password):
        self.by("login-username").fill(username)
        self.by("login-password").fill(password)
        self.by("login-submit").click()
