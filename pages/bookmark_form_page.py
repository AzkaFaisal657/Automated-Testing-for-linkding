from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class BookmarkFormPage(BasePage):
    PATH = "/bookmarks/new"

    HEADING = (By.ID, "main-heading")
    URL_INPUT = (By.ID, "id_url")
    TITLE_INPUT = (By.ID, "id_title")
    TAGS_INPUT = (By.ID, "id_tag_string")
    DESCRIPTION_INPUT = (By.ID, "id_description")
    NOTES_INPUT = (By.ID, "id_notes")
    SAVE_BUTTON = (By.CSS_SELECTOR, ".bookmarks-form input[type='submit']")
    FORM_ERROR = (
        By.XPATH,
        "//input[@id='id_url']/ancestor::div[contains(@class,'form-group')]"
        "//*[(contains(@class,'is-error') or contains(@class,'errorlist')) "
        "and normalize-space()]",
    )

    def load(self):
        self.open(self.PATH)
        self.find(self.URL_INPUT)
        return self

    def wait_until_loaded(self):
        self.find(self.URL_INPUT)
        return self

    def heading_text(self):
        return self.text_of(self.HEADING)

    def fill(self, url="", title="", tags="", description=""):
        if url:
            self.type_text(self.URL_INPUT, url)
        if title:
            self.type_text(self.TITLE_INPUT, title)
        if tags:
            self.type_text(self.TAGS_INPUT, tags)
        if description:
            self.type_text(self.DESCRIPTION_INPUT, description)
        return self

    def set_title(self, title):
        self.type_text(self.TITLE_INPUT, title)
        return self

    def save(self):
        self.click(self.SAVE_BUTTON)

    def add_bookmark(self, url, title="", tags="", description=""):
        self.fill(url, title, tags, description)
        self.save()
        self.wait_for_url_not_contains(self.PATH)

    def error_text(self):
        return self.text_of(self.FORM_ERROR)