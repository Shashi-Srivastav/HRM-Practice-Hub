class BasePage:
    PATH = "/"

    def __init__(self, page):
        self.page = page

    def open(self):
        self.page.goto(self.PATH)
        return self

    def by(self, test_id):
        return self.page.get_by_test_id(test_id)
