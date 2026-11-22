from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class LoginPage(BasePage):
    PATH = "/login/"

    USERNAME_INPUT = (By.ID, "id_username")
    PASSWORD_INPUT = (By.ID, "id_password")
    SUBMIT_BUTTON = (By.CSS_SELECTOR, "input[type='submit'], button[type='submit']")
    ERROR_MESSAGE = (By.CSS_SELECTOR, ".form-input-hint, .text-error")

    def load(self):
        self.open(self.PATH)
        return self

    def login(self, username, password):
        self.type_text(self.USERNAME_INPUT, username)
        self.type_text(self.PASSWORD_INPUT, password)
        self.click(self.SUBMIT_BUTTON)

    def error_text(self):
        return self.text_of(self.ERROR_MESSAGE)